"""
detector.py
-----------
Toàn bộ pipeline phát hiện cà chua chín/xanh:
  1. Lọc hình tròn trùng lặp trong cùng màu
  2. Lọc cắt chéo giữa hai màu (ưu tiên quả chín)
  3. Làm mượt theo thời gian (temporal smoothing)
  4. Pipeline xử lý frame chính (process_frame)
"""

import cv2
import numpy as np
from collections import deque
from typing import Optional

from .config import params, circle_history
from .utils import calculate_distance


# ---------------------------------------------------------------------------
# LỌC HÌNH TRÒN
# ---------------------------------------------------------------------------

def filter_overlapping_circles(
    circles: Optional[np.ndarray],
    threshold: float,
) -> Optional[np.ndarray]:
    """
    Loại bỏ hình tròn trùng lặp trong cùng một màu.

    Thuật toán: Sắp xếp theo bán kính giảm dần, giữ hình tròn lớn nhất
    khi hai hình tròn có tâm gần nhau hơn ``threshold``.

    Args:
        circles:   Mảng numpy shape (1, N, 3) – [x, y, radius].
        threshold: Ngưỡng khoảng cách (px) để coi là trùng lặp.

    Returns:
        Mảng numpy đã lọc hoặc None nếu không còn hình tròn.
    """
    if circles is None or len(circles[0]) == 0:
        return circles

    # Ưu tiên hình tròn lớn hơn
    sorted_circles = sorted(circles[0], key=lambda c: c[2], reverse=True)
    kept: list = []

    for circle in sorted_circles:
        if all(calculate_distance(circle, existing) >= threshold for existing in kept):
            kept.append(circle)

    return np.array([kept], dtype=np.float32) if kept else None


def filter_circles_between_colors(
    circles_red:   Optional[np.ndarray],
    circles_green: Optional[np.ndarray],
    threshold:     float,
) -> tuple[Optional[np.ndarray], Optional[np.ndarray]]:
    """
    Loại bỏ hình tròn xanh trùng vị trí với hình tròn đỏ.

    Quy tắc: Ưu tiên quả chín (đỏ) hơn quả xanh.

    Args:
        circles_red:   Mảng hình tròn đỏ.
        circles_green: Mảng hình tròn xanh.
        threshold:     Ngưỡng khoảng cách (px).

    Returns:
        Tuple ``(circles_red, circles_green_filtered)``.
    """
    if circles_red is None or circles_green is None:
        return circles_red, circles_green

    filtered_green = [
        g for g in circles_green[0]
        if all(calculate_distance(g, r) >= threshold for r in circles_red[0])
    ]

    filtered = np.array([filtered_green], dtype=np.float32) if filtered_green else None
    return circles_red, filtered


def temporal_smooth_circles(
    circles:          Optional[np.ndarray],
    color:            str,
    match_threshold:  float = 50.0,
) -> Optional[np.ndarray]:
    """
    Làm mượt vị trí hình tròn qua nhiều frame (temporal smoothing).

    Thuật toán:
      - Lưu lịch sử ``history_size`` frame.
      - Chỉ giữ hình tròn xuất hiện trong ít nhất ``confidence_threshold`` frame.
      - Tính trung bình có trọng số (frame gần = trọng số cao hơn).

    Args:
        circles:         Hình tròn frame hiện tại.
        color:           ``"red"`` hoặc ``"green"``.
        match_threshold: Ngưỡng (px) để khớp với lịch sử.

    Returns:
        Mảng hình tròn đã làm mượt hoặc None.
    """
    if not params["temporal_smoothing"] or circles is None:
        return circles

    circle_history[color].append(circles[0].tolist())

    if len(circle_history[color]) < params["confidence_threshold"]:
        return None

    stable: list = []

    for current in circles[0]:
        matches: list  = []
        weights: list  = []

        for idx, hist_frame in enumerate(reversed(circle_history[color])):
            if not hist_frame:
                continue

            weight = 1.0 / (idx + 1)          # Trọng số giảm dần theo thời gian
            closest = min(
                hist_frame,
                key=lambda h: calculate_distance(current, h),
                default=None,
            )

            if closest and calculate_distance(current, closest) < match_threshold:
                matches.append(closest)
                weights.append(weight)

        if len(matches) >= params["confidence_threshold"]:
            w_norm = np.array(weights) / sum(weights)
            averaged = np.average(np.array(matches), axis=0, weights=w_norm)
            stable.append(averaged)

    return np.array([stable], dtype=np.float32) if stable else None


# ---------------------------------------------------------------------------
# PIPELINE XỬ LÝ FRAME
# ---------------------------------------------------------------------------

def process_frame(frame: np.ndarray) -> dict:
    """
    Pipeline đầy đủ để phát hiện cà chua trong một frame.

    Các bước:
      1.  Thu nhỏ ảnh (nếu ``process_scale`` < 1.0) để tăng tốc.
      2.  Tách kênh màu BGR.
      3.  Tăng cường tương phản: R-G cho quả đỏ, G cho quả xanh.
      4.  Làm mờ kép: GaussianBlur + BilateralFilter.
      5.  Phân đoạn nhị phân theo ngưỡng.
      6.  Hình thái học: Erosion → Dilation → Morphological Closing.
      7.  MedianBlur trước Hough.
      8.  Hough Circle Transform.
      9.  Scale tọa độ về kích thước gốc.
      10. Lọc trùng lặp trong cùng màu.
      11. Lọc cắt chéo giữa hai màu.
      12. Làm mượt theo thời gian.
      13. Vẽ kết quả lên ảnh gốc.

    Args:
        frame: Ảnh BGR từ camera (numpy array).

    Returns:
        dict với các khoá:
          ``r_channel``, ``g_channel``, ``thresh_r``, ``thresh_g``,
          ``morph_r``, ``morph_g``, ``result``,
          ``ripe_count``, ``unripe_count``, ``filtered_stats``.
    """
    h, w   = frame.shape[:2]
    scale  = params["process_scale"]

    # --- Bước 1: Thu nhỏ ảnh -------------------------------------------------
    frame_proc = cv2.resize(frame, (int(w * scale), int(h * scale))) if scale < 1.0 else frame.copy()

    # --- Bước 2: Tách kênh ---------------------------------------------------
    b, g, r = cv2.split(frame_proc)

    # --- Bước 3: Tăng cường tương phản ---------------------------------------
    red_diff = np.clip(
        r.astype(np.float32) - g.astype(np.float32), 0, 255
    ).astype(np.uint8)
    green_channel = g.copy()

    # --- Bước 4: Làm mờ kép --------------------------------------------------
    blur_k = (params["blur_size"], params["blur_size"])

    blur_r = cv2.bilateralFilter(cv2.GaussianBlur(red_diff,      blur_k, 2), 9, 75, 75)
    blur_g = cv2.bilateralFilter(cv2.GaussianBlur(green_channel, blur_k, 2), 9, 75, 75)

    # --- Bước 5: Ngưỡng nhị phân ---------------------------------------------
    _, thresh_r = cv2.threshold(blur_r, params["red_threshold"],   255, cv2.THRESH_BINARY)
    _, thresh_g = cv2.threshold(blur_g, params["green_threshold"], 255, cv2.THRESH_BINARY)

    # --- Bước 6: Hình thái học -----------------------------------------------
    k1 = max(3, int(params["morph_k1_size"] * scale))
    k2 = max(3, int(params["morph_k2_size"] * scale))
    kernel_e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k1, k1))
    kernel_d = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k2, k2))

    def _morph(img: np.ndarray) -> np.ndarray:
        return cv2.morphologyEx(
            cv2.dilate(cv2.erode(img, kernel_e), kernel_d),
            cv2.MORPH_CLOSE, kernel_d,
        )

    morph_r = _morph(thresh_r)
    morph_g = _morph(thresh_g)

    # --- Bước 7: Làm mờ trước Hough -----------------------------------------
    pre_r = cv2.medianBlur(cv2.GaussianBlur(morph_r, (9, 9), 2), 5)
    pre_g = cv2.medianBlur(cv2.GaussianBlur(morph_g, (9, 9), 2), 5)

    # --- Bước 8: Hough Circle Transform --------------------------------------
    min_r_r = max(10, int(params["hough_minRadius_r"] * scale))
    max_r_r = max(min_r_r + 1, int(params["hough_maxRadius_r"] * scale))
    min_r_g = max(10, int(params["hough_minRadius_g"] * scale))
    max_r_g = max(min_r_g + 1, int(params["hough_maxRadius_g"] * scale))
    min_dist = int(params["hough_minDist"] * scale)

    hough_kwargs = dict(
        method=cv2.HOUGH_GRADIENT,
        dp=params["hough_dp"],
        minDist=min_dist,
        param1=params["hough_param1"],
        param2=params["hough_param2"],
    )

    circles_r = cv2.HoughCircles(pre_r, minRadius=min_r_r, maxRadius=max_r_r, **hough_kwargs)
    circles_g = cv2.HoughCircles(pre_g, minRadius=min_r_g, maxRadius=max_r_g, **hough_kwargs)

    # --- Bước 9: Scale tọa độ về kích thước gốc ------------------------------
    if scale < 1.0:
        inv = 1.0 / scale
        if circles_r is not None:
            circles_r = circles_r * inv
        if circles_g is not None:
            circles_g = circles_g * inv

    stats = {
        "red_before":   len(circles_r[0]) if circles_r is not None else 0,
        "green_before": len(circles_g[0]) if circles_g is not None else 0,
    }

    # --- Bước 10-11: Lọc trùng lặp ------------------------------------------
    dist_thresh = params["filter_distance_threshold"]
    circles_r = filter_overlapping_circles(circles_r, dist_thresh)
    circles_g = filter_overlapping_circles(circles_g, dist_thresh)
    circles_r, circles_g = filter_circles_between_colors(circles_r, circles_g, dist_thresh)

    # --- Bước 12: Làm mượt theo thời gian ------------------------------------
    circles_r = temporal_smooth_circles(circles_r, "red")
    circles_g = temporal_smooth_circles(circles_g, "green")

    stats["red_after"]   = len(circles_r[0]) if circles_r is not None else 0
    stats["green_after"] = len(circles_g[0]) if circles_g is not None else 0

    # --- Bước 13: Vẽ kết quả -------------------------------------------------
    result = frame.copy()

    def _draw(circles: Optional[np.ndarray], color: tuple, prefix: str) -> int:
        count = 0
        if circles is None:
            return count
        circles = np.uint16(np.around(circles))
        for idx, (cx, cy, cr) in enumerate(circles[0], start=1):
            cx = int(np.clip(cx, 0, w - 1))
            cy = int(np.clip(cy, 0, h - 1))
            cr = int(cr)

            cv2.circle(result, (cx, cy), cr, color, 4)

            center_color = (255, 255, 0) if prefix == "G" else (0, 255, 255)
            cv2.circle(result, (cx, cy), 3, center_color, -1)

            label     = f"{prefix}{idx}"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
            rx1 = max(0, cx - 20)
            ry1 = max(0, cy - cr - 30)
            rx2 = min(w, rx1 + tw + 10)
            ry2 = max(0, cy - cr - 5)

            if rx2 > rx1 and ry2 > ry1:
                cv2.rectangle(result, (rx1, ry1), (rx2, ry2), color, -1)
                text_color = (255, 255, 255) if prefix == "R" else (0, 0, 0)
                cv2.putText(
                    result, label,
                    (max(5, rx1 + 3), max(20, ry2 - 5)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, text_color, 2,
                )
            count += 1
        return count

    ripe_count   = _draw(circles_r, (0,   0, 255), "R")
    unripe_count = _draw(circles_g, (0, 255,   0), "G")

    def _resize_back(img: np.ndarray) -> np.ndarray:
        return cv2.resize(img, (w, h)) if scale < 1.0 else img

    return {
        "r_channel":      _resize_back(red_diff),
        "g_channel":      _resize_back(green_channel),
        "thresh_r":       _resize_back(thresh_r),
        "thresh_g":       _resize_back(thresh_g),
        "morph_r":        _resize_back(morph_r),
        "morph_g":        _resize_back(morph_g),
        "result":         result,
        "ripe_count":     ripe_count,
        "unripe_count":   unripe_count,
        "filtered_stats": stats,
    }
