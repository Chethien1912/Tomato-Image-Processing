"""
display.py
----------
Quản lý giao diện người dùng:
  - Tạo và đọc trackbar (cửa sổ Controls)
  - Tạo lưới hiển thị 2×4 các bước xử lý
"""

import cv2
import numpy as np

from .config import params, circle_history, fps_history, DEFAULT_TRACKBAR_VALUES
from .utils import nothing

# Kích thước mỗi ô trong lưới hiển thị
CELL_SIZE: tuple[int, int] = (320, 240)

# Cấu hình trackbar: (tên, giá_trị_khởi_tạo, giá_trị_max)
_TRACKBAR_CONFIG: list[tuple[str, int, int]] = [
    ("RedThresh",    params["red_threshold"],            255),
    ("GreenThresh",  params["green_threshold"],          255),
    ("MinRad_R",     params["hough_minRadius_r"],        200),
    ("MaxRad_R",     params["hough_maxRadius_r"],        300),
    ("MinRad_G",     params["hough_minRadius_g"],        200),
    ("MaxRad_G",     params["hough_maxRadius_g"],        300),
    ("Param1",       params["hough_param1"],             200),
    ("Param2",       params["hough_param2"],             100),
    ("FilterDist",   params["filter_distance_threshold"],200),
    ("Smoothing",    int(params["temporal_smoothing"]),    1),
    ("HistorySize",  params["history_size"],              15),
    ("Confidence",   params["confidence_threshold"],      10),
    ("ProcessScale", int(params["process_scale"] * 10),   10),
]

_WIN_CONTROLS = "Controls"


# ---------------------------------------------------------------------------
# QUẢN LÝ TRACKBAR
# ---------------------------------------------------------------------------

def create_control_window() -> None:
    """Tạo cửa sổ Controls với tất cả các trackbar."""
    cv2.namedWindow(_WIN_CONTROLS, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(_WIN_CONTROLS, 400, 700)

    for name, val, maxval in _TRACKBAR_CONFIG:
        cv2.createTrackbar(name, _WIN_CONTROLS, val, maxval, nothing)


def get_trackbar_values() -> None:
    """
    Đọc giá trị trackbar và cập nhật vào ``params``.
    Gọi mỗi frame để đồng bộ tham số real-time.
    """
    _scalar_keys = [
        ("red_threshold",            "RedThresh"),
        ("green_threshold",          "GreenThresh"),
        ("hough_minRadius_r",        "MinRad_R"),
        ("hough_minRadius_g",        "MinRad_G"),
        ("hough_param1",             "Param1"),
        ("hough_param2",             "Param2"),
        ("filter_distance_threshold","FilterDist"),
        ("confidence_threshold",     "Confidence"),
        ("history_size",             "HistorySize"),
        ("process_scale",            "ProcessScale"),
    ]

    for key, tb_name in _scalar_keys:
        raw = cv2.getTrackbarPos(tb_name, _WIN_CONTROLS)
        if key == "process_scale":
            params[key] = max(1, raw) / 10.0
        elif key in ("confidence_threshold", "history_size"):
            params[key] = max(1, raw)
        else:
            params[key] = raw

    # Đảm bảo maxRadius > minRadius
    params["hough_maxRadius_r"] = max(
        params["hough_minRadius_r"] + 1,
        cv2.getTrackbarPos("MaxRad_R", _WIN_CONTROLS),
    )
    params["hough_maxRadius_g"] = max(
        params["hough_minRadius_g"] + 1,
        cv2.getTrackbarPos("MaxRad_G", _WIN_CONTROLS),
    )

    params["temporal_smoothing"] = bool(cv2.getTrackbarPos("Smoothing", _WIN_CONTROLS))

    # Điều chỉnh kích thước lịch sử nếu thay đổi
    for color in ("red", "green"):
        from collections import deque as _deque  # noqa: PLC0415
        circle_history[color] = _deque(circle_history[color], maxlen=params["history_size"])


def reset_trackbars() -> None:
    """Đặt lại toàn bộ trackbar về giá trị mặc định."""
    for name, value in DEFAULT_TRACKBAR_VALUES:
        cv2.setTrackbarPos(name, _WIN_CONTROLS, value)

    circle_history["red"].clear()
    circle_history["green"].clear()
    fps_history.clear()


# ---------------------------------------------------------------------------
# LƯỚI HIỂN THỊ
# ---------------------------------------------------------------------------

def create_display_grid(outputs: dict, fps: float) -> np.ndarray:
    """
    Tạo lưới 2 hàng × 4 cột hiển thị các bước xử lý và thống kê.

    Layout::

        Row 1: R-G Enhanced | Green Channel | Threshold R | Threshold G
        Row 2: Morph R      | Morph G       | Result      | Statistics

    Args:
        outputs: Dict trả về từ ``process_frame()``.
        fps:     FPS hiện tại.

    Returns:
        numpy array ảnh lưới ghép (BGR).
    """
    cw, ch = CELL_SIZE

    def _cell(img: np.ndarray, title: str, color: tuple = (255, 0, 0)) -> np.ndarray:
        if len(img.shape) == 2:
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        img = cv2.resize(img, CELL_SIZE)
        cv2.putText(img, title, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        return img

    images = [
        _cell(outputs["r_channel"], "1. R-G (Red Enhanced)"),
        _cell(outputs["g_channel"], "2. Green Channel"),
        _cell(outputs["thresh_r"],  "3. Threshold Red"),
        _cell(outputs["thresh_g"],  "4. Threshold Green"),
        _cell(outputs["morph_r"],   "5. Morphology Red"),
        _cell(outputs["morph_g"],   "6. Morphology Green"),
        _cell(outputs["result"],    "7. RESULT"),
    ]

    # --- Ô thống kê + hướng dẫn ---
    stats = outputs["filtered_stats"]
    info_panel = np.zeros((ch, cw, 3), dtype=np.uint8)

    lines: list[tuple[str, tuple, float]] = [
        ("=== STATISTICS ===",                            (0, 255, 255), 0.45),
        (f"FPS: {fps:.1f}",                               (0, 255,   0), 0.45),
        ("",                                              (0,   0,   0), 0.4 ),
        (f"CHIN (ripe):   {outputs['ripe_count']}",       (255,255,255), 0.45),
        (f"  {stats['red_before']} -> {stats['red_after']} (filtered)",
                                                          (150,150,150), 0.40),
        ("",                                              (0,   0,   0), 0.4 ),
        (f"SONG (unripe): {outputs['unripe_count']}",     (255,255,255), 0.45),
        (f"  {stats['green_before']} -> {stats['green_after']} (filtered)",
                                                          (150,150,150), 0.40),
        ("",                                              (0,   0,   0), 0.4 ),
        (f"TOTAL: {outputs['ripe_count'] + outputs['unripe_count']}",
                                                          (255,255,255), 0.45),
        ("",                                              (0,   0,   0), 0.4 ),
        ("=== CONTROLS ===",                              (0, 255, 255), 0.45),
        ("[q] Quit   [c] Camera",                         (100,200,255), 0.40),
        ("[s] Save   [r] Reset",                          (100,200,255), 0.40),
        ("[d] Debug  [f] Filter info",                    (100,200,255), 0.40),
    ]

    for i, (text, color, fscale) in enumerate(lines):
        cv2.putText(
            info_panel, text,
            (10, 20 + i * 14),
            cv2.FONT_HERSHEY_SIMPLEX, fscale, color, 1,
        )

    row1 = np.hstack(images[:4])
    row2 = np.hstack([images[4], images[5], images[6], info_panel])
    return np.vstack([row1, row2])
