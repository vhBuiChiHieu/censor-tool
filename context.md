# Image Censor Tool - Project Context

> **Version:** 1.0.3 | **Created:** 2026-01-22 | **Status:** In Development

---

## 📋 Mô Tả Ứng Dụng

### Mục đích
Ứng dụng desktop Python đơn giản để censor (làm mờ) các vùng trên ảnh. Phục vụ công việc cần che thông tin nhạy cảm nhanh chóng.

### Tính năng chính
| Feature | Mô tả |
|---------|-------|
| Load Image | Chọn ảnh đầu vào (PNG, JPG, JPEG, BMP, TIFF) |
| Output Folder | Chọn thư mục lưu ảnh đã censor |
| Region Selection | Vẽ hình chữ nhật hoặc freehand bằng chuột để chọn vùng |
| Blur Effect | Làm mờ vùng được chọn với intensity tùy chỉnh (0-100) |
| Undo | Hoàn tác thao tác blur trước đó |
| Save | Lưu nhanh ảnh với chất lượng gốc |
| Zoom | Zoom in/out ảnh (25% - 400%) |
| Keyboard Shortcuts | Ctrl+O, Ctrl+Z, Ctrl+S |

### Yêu cầu quan trọng
- ✅ Giao diện tối giản nhất có thể
- ✅ Chạy đúng, tối ưu hiệu suất
- ✅ **Giữ nguyên chất lượng và phân giải ảnh gốc**

---

## 🛠 Tech Stack

| Component | Technology | Version |
|-----------|------------|---------|
| Language | Python | 3.x |
| GUI | Tkinter | Built-in |
| Image Processing | Pillow (PIL) | Latest |
| Build Tool | N/A | Single script |

---

## 📁 Cấu Trúc Dự Án

```
Censor-tool/
├── context.md          # File này - mô tả và theo dõi dự án
├── main.py             # Entry point - chứa toàn bộ logic
├── requirements.txt    # Dependencies
└── README.md           # Hướng dẫn sử dụng
```

---

## 📊 Tiến Độ Phát Triển

### Phase 1: Setup & Core ✅ COMPLETED
- [x] Tạo implementation plan
- [x] Tạo context.md
- [x] Khởi tạo project structure
- [x] Tạo requirements.txt
- [x] Tạo main.py với GUI cơ bản

### Phase 2: Features ✅ COMPLETED
- [x] Image loading & display
- [x] Region selection với chuột
- [x] Blur effect implementation
- [x] Undo functionality
- [x] Save functionality

### Phase 3: Polish ✅ COMPLETED
- [x] Testing với nhiều kích thước ảnh
- [x] Kiểm tra chất lượng output
- [x] Tối ưu performance nếu cần

---

## 📝 Change Log

### v1.0.3 (2026-01-26)
- ⌨️ Thêm **Keyboard Shortcuts**:
  - `Ctrl+O`: Mở ảnh mới
  - `Ctrl+Z`: Undo thao tác
  - `Ctrl+S`: Lưu nhanh
- 🔧 Thêm **ô nhập số** cho Blur Intensity (bên cạnh slider)
  - Click vào để nhập trực tiếp giá trị (0-100)
  - Đồng bộ 2 chiều với slider
- 🐛 **Sửa lỗi khoanh vùng bị lệch** khi zoom và scroll ảnh
  - Chuyển đổi đúng viewport coords → canvas coords

### v1.0.2 (2026-01-22)
- 🔍 Thêm **Zoom In/Out** cho ảnh độ phân giải cao
  - Nút ➕/➖ hoặc cuộn chuột để zoom
  - Nút **Fit** để reset về kích thước vừa canvas
  - Zoom range: 25% - 400%
- 📜 Thêm scrollbars khi zoom lớn

### v1.0.1 (2026-01-22)
- ✨ Thêm chế độ **Freehand** (vẽ tự do) bên cạnh Rectangle
- 🔧 Thay đổi min blur radius từ 5 → 0
- 📝 Cập nhật UI với toggle mode: Rectangle / Freehand

### v1.0.0 (2026-01-22)
- 🎉 Khởi tạo dự án
- 📄 Tạo implementation plan
- 📄 Tạo context.md
- ✅ Hoàn thành main.py với đầy đủ tính năng:
  - Load ảnh (PNG, JPG, JPEG, BMP, TIFF, WEBP)
  - Hiển thị ảnh với scale tự động
  - Vẽ vùng blur bằng chuột
  - Blur với intensity tùy chỉnh (5-100)
  - Undo tối đa 10 bước
  - Save với chất lượng gốc (JPEG quality=100, PNG compress_level=0)

---

## 🔧 Cách Chạy

```powershell
# Cài đặt dependencies
pip install -r requirements.txt

# Chạy ứng dụng
python main.py
```

---

## 💡 Notes

### Technical Decisions
1. **Single File Architecture**: Toàn bộ logic trong `main.py` để đơn giản hóa
2. **Dual Image Storage**: Lưu cả ảnh gốc (full resolution) và ảnh hiển thị (scaled) để đảm bảo chất lượng
3. **History Stack**: Sử dụng list để lưu trữ states cho undo, giới hạn 10 states

### Known Limitations
- Chỉ có mode Blur (có thể mở rộng thêm mosaic, pixelate sau)
- Chưa hỗ trợ batch processing nhiều ảnh

## 📌 Rules
- Mọi cập nhật mới cần được update vào file này.