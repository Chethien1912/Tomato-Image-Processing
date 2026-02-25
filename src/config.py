"""
config.py
---------
Chứa tất cả tham số cấu hình cho hệ thống phát hiện cà chua.
Thay đổi tại đây để áp dụng toàn bộ dự án.
"""

from collections import deque

# ==================== THAM SỐ CẤU HÌNH ====================
params: dict = {
    # Ngưỡng phân đoạn màu
    "red_threshold":   120,   # Ngưỡng tách vùng đỏ (kênh R-G)
    "green_threshold": 120,   # Ngưỡng tách vùng xanh (kênh G)

    # Tham số làm mờ và xử lý hình thái
    "blur_size":       5,     # Kích thước kernel Gaussian Blur
    "morph_k1_size":   25,    # Kích thước kernel Erosion
    "morph_k2_size":   25,    # Kích thước kernel Dilation

    # Tham số Hough Circle Transform
    "hough_dp":        1,     # Tỉ lệ nghịch đảo độ phân giải accumulator
    "hough_minDist":   110,   # Khoảng cách tối thiểu giữa các tâm (px)
    "hough_param1":    16,    # Ngưỡng cao Canny Edge Detection
    "hough_param2":    16,    # Ngưỡng accumulator xác nhận hình tròn

    # Giới hạn bán kính phát hiện (px)
    "hough_minRadius_r": 50,
    "hough_maxRadius_r": 120,
    "hough_minRadius_g": 50,
    "hough_maxRadius_g": 120,

    # Tham số lọc và làm mượt
    "filter_distance_threshold": 110,  # Ngưỡng lọc hình tròn trùng lặp (px)
    "temporal_smoothing":        True, # Bật/tắt làm mượt theo thời gian
    "history_size":              8,    # Số khung hình lưu lịch sử
    "confidence_threshold":      4,    # Số lần xuất hiện tối thiểu để xác nhận
    "process_scale":             1.0,  # Tỉ lệ thu nhỏ ảnh xử lý (1.0 = 100%)
}

# Giá trị mặc định dùng để reset trackbar
DEFAULT_TRACKBAR_VALUES: list[tuple[str, int]] = [
    ("RedThresh",    50),
    ("GreenThresh", 120),
    ("MinRad_R",     55),
    ("MaxRad_R",    120),
    ("MinRad_G",     50),
    ("MaxRad_G",    160),
    ("Param1",       16),
    ("Param2",       16),
    ("FilterDist",  110),
    ("Smoothing",     1),
    ("HistorySize",   8),
    ("Confidence",    4),
    ("ProcessScale", 10),
]

# ==================== LỊCH SỬ PHÁT HIỆN ====================
circle_history: dict = {
    "red":   deque(maxlen=params["history_size"]),
    "green": deque(maxlen=params["history_size"]),
}

fps_history: deque = deque(maxlen=30)
