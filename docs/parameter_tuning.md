# Hướng dẫn Tinh chỉnh Tham số

Tài liệu này giúp bạn điều chỉnh tham số để đạt kết quả tốt nhất
trong các điều kiện ánh sáng và khoảng cách khác nhau.

---

## Bảng tham số đầy đủ

| Tên trackbar | Tham số | Mặc định | Phạm vi | Ảnh hưởng khi tăng |
|---|---|---|---|---|
| `RedThresh` | `red_threshold` | 120 | 0–255 | Ít vùng đỏ được phát hiện (chặt hơn) |
| `GreenThresh` | `green_threshold` | 120 | 0–255 | Ít vùng xanh được phát hiện |
| `MinRad_R` | `hough_minRadius_r` | 50 | 0–200 | Bỏ qua quả nhỏ hơn |
| `MaxRad_R` | `hough_maxRadius_r` | 120 | 0–300 | Cho phép phát hiện quả lớn hơn |
| `MinRad_G` | `hough_minRadius_g` | 50 | 0–200 | Bỏ qua quả xanh nhỏ hơn |
| `MaxRad_G` | `hough_maxRadius_g` | 120 | 0–300 | Cho phép phát hiện quả xanh lớn hơn |
| `Param1` | `hough_param1` | 16 | 1–200 | Ít cạnh được phát hiện (ít nhiễu, ít hình tròn) |
| `Param2` | `hough_param2` | 16 | 1–100 | Khó xác nhận hơn (giảm false positive) |
| `FilterDist` | `filter_distance_threshold` | 110 | 0–200 | Lọc chặt quả gần nhau hơn |
| `Smoothing` | `temporal_smoothing` | 1 | 0–1 | – |
| `HistorySize` | `history_size` | 8 | 1–15 | Phản ứng chậm hơn, ổn định hơn |
| `Confidence` | `confidence_threshold` | 4 | 1–10 | Cần xuất hiện nhiều lần hơn mới xác nhận |
| `ProcessScale` | `process_scale` | 10 | 1–10 | Thu nhỏ ảnh nhiều hơn (FPS cao, kém chính xác) |

---

## Điều chỉnh theo điều kiện ánh sáng

### ☀️ Ánh sáng mạnh / ngoài trời

| Vấn đề | Giải pháp |
|--------|-----------|
| Phát hiện quá nhiều hình tròn sai | Tăng `Param2` lên 25–40 |
| Màu đỏ bị bão hòa, mất cạnh | Tăng `RedThresh` lên 140–160 |
| Nhiều vùng xanh giả (bóng đổ) | Tăng `GreenThresh` lên 140–160 |

### 💡 Ánh sáng yếu / trong nhà

| Vấn đề | Giải pháp |
|--------|-----------|
| Không phát hiện được quả chín | Giảm `RedThresh` xuống 80–100 |
| Hough không tìm ra hình tròn | Giảm `Param1` xuống 10–12, `Param2` xuống 10–14 |
| Nhiều nhiễu nhỏ | Tăng `Confidence` lên 5–7 |

### 🔦 Ánh sáng không đều (một bên sáng, một bên tối)

| Vấn đề | Giải pháp |
|--------|-----------|
| Chỉ phát hiện 1 nửa quả | Giảm `Param1` xuống 10–14 |
| Quả bị phát hiện 2 lần | Tăng `FilterDist` lên 130–150 |

---

## Điều chỉnh theo khoảng cách camera

### 📷 Camera gần (< 30 cm)

```
MinRad_R: 80–100   MaxRad_R: 160–200
MinRad_G: 80–100   MaxRad_G: 160–200
FilterDist: 140–160
```

### 📷 Camera trung bình (30–60 cm) – mặc định

```
MinRad_R: 50       MaxRad_R: 120
MinRad_G: 50       MaxRad_G: 120
FilterDist: 110
```

### 📷 Camera xa (> 60 cm)

```
MinRad_R: 20–40    MaxRad_R: 70–90
MinRad_G: 20–40    MaxRad_G: 70–90
FilterDist: 60–80
```

---

## Tối ưu tốc độ (FPS)

| Biện pháp | Tác dụng |
|-----------|----------|
| Giảm `ProcessScale` xuống 5–7 | FPS tăng 2–4× |
| Giảm `HistorySize` xuống 3–5 | Ít tính toán temporal |
| Tắt `Smoothing` (= 0) | Bỏ temporal smoothing |

---

## Gỡ lỗi khi không phát hiện quả

1. Nhấn `d` để mở cửa sổ debug.
2. Kiểm tra ô **Threshold Red** / **Threshold Green**:
   - Nếu quả **không sáng trắng** → giảm ngưỡng tương ứng.
   - Nếu **quá nhiều vùng trắng** (nhiễu) → tăng ngưỡng.
3. Kiểm tra ô **Morphology**:
   - Quả nên là vùng trắng tròn, đặc, không có lỗ hổng.
4. Nếu vẫn không ra → giảm `Param1` và `Param2` từng bước 2 đơn vị.
