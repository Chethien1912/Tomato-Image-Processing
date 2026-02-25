"""
utils.py
--------
Các hàm tiện ích chung:
  - Tính khoảng cách Euclid giữa hai hình tròn
  - Tính FPS làm mượt (trimmed mean)
  - Hàm callback rỗng cho OpenCV trackbar
"""

import numpy as np
from .config import fps_history


def nothing(_: int) -> None:
    """Callback rỗng bắt buộc cho cv2.createTrackbar."""


def calculate_distance(c1, c2) -> float:
    """
    Khoảng cách Euclid giữa tâm hai hình tròn.

    Args:
        c1: Mảng [x, y, r] của hình tròn thứ nhất.
        c2: Mảng [x, y, r] của hình tròn thứ hai.

    Returns:
        Khoảng cách (float) giữa hai tâm.
    """
    return float(np.hypot(c2[0] - c1[0], c2[1] - c1[1]))


def calculate_smooth_fps(current_fps: float) -> float:
    """
    Tính FPS trung bình theo thuật toán Trimmed Mean (loại 10% đầu/cuối).

    Args:
        current_fps: FPS tức thời của frame hiện tại.

    Returns:
        FPS trung bình đã làm mượt.
    """
    fps_history.append(current_fps)

    if len(fps_history) < 5:
        return current_fps

    sorted_fps = sorted(fps_history)
    trim = max(1, len(sorted_fps) // 10)
    trimmed = sorted_fps[trim:-trim] if len(sorted_fps) > 4 else sorted_fps

    return float(np.mean(trimmed))
