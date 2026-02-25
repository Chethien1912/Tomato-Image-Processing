"""
test_detection.py
-----------------
13 test case kiểm thử hệ thống phát hiện cà chua.

Chạy:  pytest tests/ -v
"""

import sys
import os

import numpy as np
import pytest

# Thêm thư mục gốc vào sys.path để import src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.utils import calculate_distance, calculate_smooth_fps
from src.config import params, fps_history, circle_history
from src.detector import (
    filter_overlapping_circles,
    filter_circles_between_colors,
    temporal_smooth_circles,
    process_frame,
)


# ---------------------------------------------------------------------------
# NHÓM 1 – Hàm tiện ích (utils.py)
# ---------------------------------------------------------------------------

def test_01_tinh_khoang_cach_hai_diem_thuong():
    """TC01: calculate_distance trả về khoảng cách Euclid đúng."""
    c1 = [0, 0, 10]
    c2 = [3, 4, 10]
    assert calculate_distance(c1, c2) == pytest.approx(5.0)


def test_02_tinh_khoang_cach_hai_diem_trung_nhau():
    """TC02: calculate_distance bằng 0 khi hai tâm trùng nhau."""
    c = [50, 50, 30]
    assert calculate_distance(c, c) == pytest.approx(0.0)


def test_03_tinh_fps_lam_muot_voi_it_du_lieu():
    """TC03: calculate_smooth_fps trả về giá trị đầu vào khi dữ liệu < 5 frame."""
    fps_history.clear()
    result = calculate_smooth_fps(25.0)
    assert result == pytest.approx(25.0)


def test_04_tinh_fps_lam_muot_voi_nhieu_du_lieu():
    """TC04: calculate_smooth_fps trả về số dương sau nhiều frame."""
    fps_history.clear()
    for _ in range(10):
        calculate_smooth_fps(30.0)
    result = calculate_smooth_fps(30.0)
    assert result > 0


# ---------------------------------------------------------------------------
# NHÓM 2 – Lọc hình tròn (detector.py)
# ---------------------------------------------------------------------------

def test_05_loc_hinh_tron_dau_vao_none():
    """TC05: filter_overlapping_circles trả về None khi đầu vào là None."""
    result = filter_overlapping_circles(None, threshold=50)
    assert result is None


def test_06_loc_hinh_tron_khong_co_trung_lap():
    """TC06: filter_overlapping_circles giữ nguyên khi không có hình tròn trùng."""
    circles = np.array([[[50, 50, 20], [200, 200, 20]]], dtype=np.float32)
    result = filter_overlapping_circles(circles, threshold=50)
    assert result is not None
    assert len(result[0]) == 2


def test_07_loc_hinh_tron_loai_bo_cai_goi_hon():
    """TC07: filter_overlapping_circles giữ hình tròn LỚN nhất trong nhóm trùng."""
    # Hai hình tròn gần nhau (dist < threshold), khác bán kính
    circles = np.array([[[100, 100, 40], [105, 105, 20]]], dtype=np.float32)
    result = filter_overlapping_circles(circles, threshold=50)
    assert result is not None
    assert len(result[0]) == 1
    assert result[0][0][2] == pytest.approx(40)  # Giữ cái lớn hơn (r=40)


def test_08_loc_cat_cheo_xanh_trung_do_bi_loai():
    """TC08: filter_circles_between_colors loại quả xanh trùng vị trí với quả đỏ."""
    circles_r = np.array([[[100, 100, 30]]], dtype=np.float32)
    circles_g = np.array([[[102, 102, 28]]], dtype=np.float32)  # Gần quả đỏ
    _, result_g = filter_circles_between_colors(circles_r, circles_g, threshold=50)
    assert result_g is None


def test_09_loc_cat_cheo_xanh_khong_trung_duoc_giu():
    """TC09: filter_circles_between_colors giữ quả xanh không trùng với đỏ."""
    circles_r = np.array([[[100, 100, 30]]], dtype=np.float32)
    circles_g = np.array([[[300, 300, 28]]], dtype=np.float32)  # Xa quả đỏ
    _, result_g = filter_circles_between_colors(circles_r, circles_g, threshold=50)
    assert result_g is not None
    assert len(result_g[0]) == 1


def test_10_loc_cat_cheo_dau_vao_none():
    """TC10: filter_circles_between_colors an toàn khi một trong hai là None."""
    circles_r = np.array([[[100, 100, 30]]], dtype=np.float32)
    r, g = filter_circles_between_colors(circles_r, None, threshold=50)
    assert g is None
    assert r is not None


# ---------------------------------------------------------------------------
# NHÓM 3 – Tham số cấu hình (config.py)
# ---------------------------------------------------------------------------

def test_11_params_co_day_du_khoa_bat_buoc():
    """TC11: params chứa đủ 17 khóa cấu hình bắt buộc."""
    required_keys = [
        "red_threshold", "green_threshold",
        "blur_size", "morph_k1_size", "morph_k2_size",
        "hough_dp", "hough_minDist", "hough_param1", "hough_param2",
        "hough_minRadius_r", "hough_maxRadius_r",
        "hough_minRadius_g", "hough_maxRadius_g",
        "filter_distance_threshold", "temporal_smoothing",
        "history_size", "confidence_threshold",
    ]
    for key in required_keys:
        assert key in params, f"Thiếu khóa: {key}"


# ---------------------------------------------------------------------------
# NHÓM 4 – Pipeline process_frame (detector.py)
# ---------------------------------------------------------------------------

def test_12_process_frame_tra_ve_dung_cau_truc():
    """TC12: process_frame trả về dict với đủ các khóa cần thiết."""
    dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    # Không có quả nào → đảm bảo pipeline không crash
    result = process_frame(dummy_frame)

    required_output_keys = [
        "r_channel", "g_channel",
        "thresh_r", "thresh_g",
        "morph_r", "morph_g",
        "result", "ripe_count", "unripe_count", "filtered_stats",
    ]
    for key in required_output_keys:
        assert key in result, f"Thiếu khóa đầu ra: {key}"


def test_13_process_frame_so_luong_qua_khong_am():
    """TC13: ripe_count và unripe_count không bao giờ âm."""
    dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    result = process_frame(dummy_frame)
    assert result["ripe_count"] >= 0
    assert result["unripe_count"] >= 0
