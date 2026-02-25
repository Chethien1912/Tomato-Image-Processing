# Ảnh kết quả Demo

Thư mục này dùng để lưu ảnh chụp màn hình / kết quả khi chương trình chạy.

## Cách thêm ảnh demo

Trong khi chương trình đang chạy, nhấn **`s`** để lưu ảnh kết quả tự động:

```
tomato_3R_2G.png   ← 3 quả chín, 2 quả xanh
```

Sau đó di chuyển file vào thư mục này để làm tư liệu đồ án.

## Cấu trúc đề xuất

```
assets/demo/
├── demo_indoor.png        ← Kết quả trong nhà
├── demo_outdoor.png       ← Kết quả ngoài trời
├── demo_low_light.png     ← Ánh sáng yếu
└── demo_grid_view.png     ← Toàn bộ lưới 8 panel
```

## Lưu ý

- Ảnh PNG/JPG bị loại khỏi git tracking (xem `.gitignore`).
- Nếu muốn commit ảnh demo, thêm ngoại lệ vào `.gitignore`:
  ```
  !assets/demo/*.png
  ```
