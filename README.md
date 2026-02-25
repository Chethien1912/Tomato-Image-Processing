# 🍅 Phát Hiện & Đếm Cà Chua – Hybrid Method (R-G + G)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-green?logo=opencv)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

> Hệ thống phát hiện và đếm cà chua **chín (đỏ)** / **xanh (chưa chín)** theo thời gian thực từ webcam,
> sử dụng xử lý ảnh màu RGB kết hợp thuật toán **Hough Circle Transform**.

---

## 📋 Mục lục

- [Tính năng](#-tính-năng)
- [Cấu trúc dự án](#-cấu-trúc-dự-án)
- [Yêu cầu & Cài đặt](#-yêu-cầu--cài-đặt)
- [Chạy chương trình](#-chạy-chương-trình)
- [Phím tắt](#-phím-tắt)
- [Bảng tham số](#-bảng-tham-số)
- [Thuật toán](#-thuật-toán)
- [Thông tin đồ án](#-thông-tin-đồ-án)

---

## ✨ Tính năng

| Tính năng | Mô tả |
|-----------|-------|
| Phát hiện màu | Tách kênh R-G (quả chín) và kênh G (quả xanh) |
| Hình thái học | Erosion → Dilation → Morphological Closing |
| Hough Circles | Phát hiện hình tròn với tham số điều chỉnh real-time |
| Lọc trùng lặp | Loại bỏ hình tròn chồng lên nhau trong cùng màu |
| Ưu tiên màu | Quả chín luôn được ưu tiên hơn quả xanh |
| Temporal smoothing | Làm mượt kết quả theo lịch sử nhiều frame |
| Lưới hiển thị | 2×4 panel hiển thị từng bước xử lý |
| Trackbar | Điều chỉnh toàn bộ tham số trực tiếp không cần khởi động lại |

---

## 📁 Cấu trúc dự án

```
tomato-detection/
├── main.py                         ← Entry point gốc (python main.py)
├── requirements.txt
├── LICENSE
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── config.py                   ← Tham số cấu hình & lịch sử phát hiện
│   ├── utils.py                    ← Hàm tiện ích (khoảng cách, FPS)
│   ├── detector.py                 ← Pipeline xử lý ảnh & phát hiện hình tròn
│   ├── display.py                  ← Trackbar UI & lưới hiển thị
│   └── main.py                     ← Vòng lặp camera chính
├── docs/
│   ├── algorithm_explanation.md    ← Giải thích 13 bước pipeline
│   └── parameter_tuning.md        ← Bảng chỉnh tham số + điều kiện ánh sáng
├── tests/
│   └── test_detection.py           ← 13 test case
└── assets/
    ├── samples/README.md           ← Hướng dẫn thêm ảnh mẫu
    └── demo/README.md              ← Hướng dẫn thêm ảnh kết quả
```

---

## ⚙️ Yêu cầu & Cài đặt

**Yêu cầu hệ thống:** Python 3.10+, webcam (USB hoặc tích hợp)

```bash
# 1. Clone repository
git clone https://github.com/<your-username>/tomato-detection.git
cd tomato-detection

# 2. Tạo môi trường ảo (khuyến nghị)
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS

# 3. Cài đặt thư viện
pip install -r requirements.txt
```

---

## 🚀 Chạy chương trình

```bash
# Chạy detection
python main.py

# Chạy test
pytest tests/ -v
```

---

## ⌨️ Phím tắt

| Phím | Chức năng |
|------|-----------|
| `q` | Thoát chương trình |
| `c` | Chuyển sang camera tiếp theo |
| `s` | Lưu ảnh kết quả (`tomato_<R>R_<G>G.png`) |
| `r` | Reset toàn bộ trackbar về giá trị mặc định |
| `d` | Bật / tắt cửa sổ debug từng bước xử lý |
| `f` | Bật / tắt in thống kê lọc ra console |

---

## 🎛️ Bảng tham số

Tất cả tham số có thể điều chỉnh trực tiếp qua trackbar khi chương trình đang chạy.

| Trackbar | Tham số trong code | Mặc định | Phạm vi | Mô tả |
|----------|--------------------|----------|---------|-------|
| `RedThresh` | `red_threshold` | 120 | 0–255 | Ngưỡng tách vùng đỏ (kênh R-G) |
| `GreenThresh` | `green_threshold` | 120 | 0–255 | Ngưỡng tách vùng xanh (kênh G) |
| `MinRad_R` | `hough_minRadius_r` | 50 | 0–200 | Bán kính nhỏ nhất quả chín (px) |
| `MaxRad_R` | `hough_maxRadius_r` | 120 | 0–300 | Bán kính lớn nhất quả chín (px) |
| `MinRad_G` | `hough_minRadius_g` | 50 | 0–200 | Bán kính nhỏ nhất quả xanh (px) |
| `MaxRad_G` | `hough_maxRadius_g` | 120 | 0–300 | Bán kính lớn nhất quả xanh (px) |
| `Param1` | `hough_param1` | 16 | 0–200 | Ngưỡng cao Canny Edge Detection |
| `Param2` | `hough_param2` | 16 | 0–100 | Ngưỡng accumulator Hough xác nhận tròn |
| `FilterDist` | `filter_distance_threshold` | 110 | 0–200 | Ngưỡng lọc hình tròn trùng lặp (px) |
| `Smoothing` | `temporal_smoothing` | 1 (on) | 0–1 | Bật/tắt làm mượt theo thời gian |
| `HistorySize` | `history_size` | 8 | 1–15 | Số frame lưu lịch sử |
| `Confidence` | `confidence_threshold` | 4 | 1–10 | Số lần xuất hiện tối thiểu để xác nhận |
| `ProcessScale` | `process_scale` | 10 (=1.0) | 1–10 | Tỉ lệ thu nhỏ ảnh xử lý (×0.1) |

---

## 🔬 Thuật toán

Xem chi tiết tại [docs/algorithm_explanation.md](docs/algorithm_explanation.md).

```
Frame BGR
  │
  ├─ 1.  Thu nhỏ ảnh (process_scale)
  ├─ 2.  Tách kênh → R-G diff (đỏ) / G channel (xanh)
  ├─ 3.  Tăng cường tương phản
  ├─ 4.  GaussianBlur + BilateralFilter
  ├─ 5.  Threshold nhị phân
  ├─ 6.  Erosion → Dilation → Closing
  ├─ 7.  MedianBlur + GaussianBlur
  ├─ 8.  HoughCircles (HOUGH_GRADIENT)
  ├─ 9.  Scale tọa độ về kích thước gốc
  ├─ 10. Lọc trùng lặp trong cùng màu
  ├─ 11. Lọc cắt chéo đỏ/xanh (ưu tiên đỏ)
  ├─ 12. Temporal smoothing (trung bình có trọng số)
  └─ 13. Vẽ hình tròn + nhãn lên ảnh kết quả
```

---

## 📚 Thông tin đồ án

| Mục | Nội dung |
|-----|----------|
| Môn học | Xử lý ảnh / Thị giác máy tính |
| Phương pháp | Phân đoạn màu RGB + Hough Circle Transform |
| Ngôn ngữ | Python 3.10+ |
| Thư viện chính | OpenCV 4.8, NumPy 1.24 |
| Dữ liệu đầu vào | Webcam thời gian thực |
| Đầu ra | Số lượng quả chín / xanh + visualization |

---

## 📜 License

[MIT](LICENSE)
