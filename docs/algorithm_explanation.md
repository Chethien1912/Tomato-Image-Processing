# Giải thích Pipeline Phát hiện Cà Chua – 13 Bước

Pipeline được thực thi bên trong hàm `process_frame()` tại [src/detector.py](../src/detector.py).

---

## Tổng quan luồng xử lý

```
Frame BGR (từ webcam)
        │
  ┌─────▼──────────────────────────────────────────────────┐
  │ Bước 1  – Thu nhỏ ảnh                                  │
  │ Bước 2  – Tách kênh màu                                │
  │ Bước 3  – Tăng cường tương phản                        │
  │ Bước 4  – Làm mờ kép (Gaussian + Bilateral)            │
  │ Bước 5  – Ngưỡng nhị phân                              │
  │ Bước 6  – Hình thái học                                │
  │ Bước 7  – Làm mờ trước Hough                           │
  │ Bước 8  – Hough Circle Transform                       │
  │ Bước 9  – Scale tọa độ về kích thước gốc               │
  │ Bước 10 – Lọc trùng lặp trong cùng màu                 │
  │ Bước 11 – Lọc cắt chéo đỏ/xanh                        │
  │ Bước 12 – Temporal smoothing                           │
  │ Bước 13 – Vẽ kết quả                                   │
  └─────────────────────────────────────────────────────────┘
        │
   Ảnh kết quả + số lượng quả
```

---

## Chi tiết từng bước

### Bước 1 – Thu nhỏ ảnh (`process_scale`)

```
frame_proc = cv2.resize(frame, (int(w * scale), int(h * scale)))
```

- Mục đích: Giảm độ phân giải để tăng tốc xử lý.
- `process_scale = 1.0` → không thay đổi kích thước (khuyến nghị khi dùng camera HD).
- `process_scale = 0.5` → giảm còn 50%, tốc độ tăng ~4× nhưng giảm độ chính xác.

---

### Bước 2 – Tách kênh màu

```
b, g, r = cv2.split(frame_proc)
```

OpenCV lưu ảnh theo thứ tự **BGR**, không phải RGB.

---

### Bước 3 – Tăng cường tương phản

| Mục tiêu | Công thức | Lý do |
|----------|-----------|-------|
| Quả chín (đỏ) | `R - G` (clip 0–255) | Vùng đỏ có R >> G, sự chênh lệch nổi bật hơn |
| Quả xanh | Kênh `G` trực tiếp | Quả xanh có G cao nhất trong 3 kênh |

---

### Bước 4 – Làm mờ kép

```
blur = cv2.bilateralFilter(cv2.GaussianBlur(img, (5, 5), 2), 9, 75, 75)
```

- **GaussianBlur**: Làm mờ tổng thể, giảm nhiễu nhỏ.
- **BilateralFilter**: Làm mờ **giữ cạnh** – bảo tồn biên giữa quả và nền.

---

### Bước 5 – Ngưỡng nhị phân

```
_, thresh = cv2.threshold(blur, threshold_value, 255, cv2.THRESH_BINARY)
```

Chuyển ảnh grayscale thành ảnh trắng/đen.
- Pixel > ngưỡng → **trắng** (255) = vùng đối tượng
- Pixel ≤ ngưỡng → **đen** (0) = nền

---

### Bước 6 – Hình thái học

```
morph = Closing( Dilation( Erosion(thresh) ) )
```

| Phép toán | Tác dụng |
|-----------|----------|
| **Erosion** | Xóa nhiễu nhỏ, thu hẹp vùng sáng |
| **Dilation** | Khôi phục vùng đối tượng, lấp lỗ nhỏ |
| **Closing** | Lấp các lỗ hổng lớn bên trong vùng quả |

Kernel sử dụng hình **ellipse** (`MORPH_ELLIPSE`) – phù hợp với dạng tròn của cà chua.

---

### Bước 7 – Làm mờ trước Hough

```
pre = cv2.medianBlur(cv2.GaussianBlur(morph, (9, 9), 2), 5)
```

- **GaussianBlur (9×9)**: Làm mịn cạnh.
- **MedianBlur (5)**: Loại bỏ nhiễu muối tiêu còn sót.

> Hough Circle Transform hoạt động tốt nhất với ảnh grayscale đã làm mờ.

---

### Bước 8 – Hough Circle Transform

```python
circles = cv2.HoughCircles(
    img, cv2.HOUGH_GRADIENT,
    dp=1, minDist=110,
    param1=16, param2=16,
    minRadius=50, maxRadius=120
)
```

| Tham số | Ý nghĩa |
|---------|---------|
| `dp` | Tỉ lệ nghịch đảo độ phân giải accumulator (1 = bằng ảnh gốc) |
| `minDist` | Khoảng cách tối thiểu giữa hai tâm (tránh phát hiện cùng 1 quả 2 lần) |
| `param1` | Ngưỡng cao của Canny Edge (thấp = nhạy hơn) |
| `param2` | Ngưỡng accumulator (thấp = phát hiện nhiều hơn, có thể sai) |
| `minRadius/maxRadius` | Lọc theo kích thước quả cà chua thực tế |

**Nguyên lý**: Mỗi điểm cạnh vote cho các tâm hình tròn có thể có. Tâm nhận đủ vote sẽ được xác nhận.

---

### Bước 9 – Scale tọa độ về kích thước gốc

Nếu ảnh đã thu nhỏ ở Bước 1, tọa độ `(x, y, r)` phải nhân với `1/scale` để khớp với ảnh gốc.

---

### Bước 10 – Lọc trùng lặp trong cùng màu

```
Sắp xếp theo radius giảm dần
→ Giữ hình tròn lớn nhất
→ Loại bỏ hình tròn nào có tâm cách < filter_distance_threshold
```

---

### Bước 11 – Lọc cắt chéo đỏ/xanh

**Quy tắc**: Nếu hình tròn xanh quá gần hình tròn đỏ → loại bỏ hình tròn xanh.

Lý do: Quả gần chín có thể kích hoạt cả hai kênh, nên ưu tiên phân loại là **chín**.

---

### Bước 12 – Temporal Smoothing

```
Lịch sử N frame  →  Weighted Average  →  Hình tròn ổn định
```

- Trọng số: Frame gần = trọng số cao hơn (`weight = 1 / (idx + 1)`).
- Chỉ xác nhận hình tròn xuất hiện ≥ `confidence_threshold` lần liên tiếp.
- Loại bỏ phát hiện nhấp nháy (flickering) do nhiễu.

---

### Bước 13 – Vẽ kết quả

| Thành phần | Mô tả |
|------------|-------|
| Đường tròn đỏ | Quả cà chua chín, dày 4px |
| Đường tròn xanh | Quả cà chua xanh, dày 4px |
| Tâm (điểm) | Cyan cho quả chín, vàng cho quả xanh |
| Nhãn `R1, R2...` | Đánh số quả chín |
| Nhãn `G1, G2...` | Đánh số quả xanh |
