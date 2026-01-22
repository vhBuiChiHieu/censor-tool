# 🖼️ Image Censor Tool

Ứng dụng desktop đơn giản để làm mờ (blur) các vùng trên ảnh.

## ✨ Tính năng

- 📂 Load ảnh từ file (PNG, JPG, JPEG, BMP, TIFF)
- 🎯 Vẽ vùng cần blur bằng chuột
- 🔧 Điều chỉnh mức độ blur
- ↩️ Undo thao tác
- 💾 Save nhanh với chất lượng gốc

## 🚀 Cài đặt

```powershell
# Clone hoặc download project
cd Censor-tool

# Cài đặt dependencies
pip install -r requirements.txt
```

## 📖 Sử dụng

```powershell
python main.py
```

### Các bước:
1. Click **"Open Image"** để chọn ảnh cần censor
2. Click **"Output Folder"** để chọn thư mục lưu
3. Điều chỉnh **Blur Intensity** theo mong muốn
4. **Kéo chuột** trên ảnh để vẽ vùng cần blur
5. Thả chuột → vùng được blur ngay lập tức
6. Click **"Undo"** nếu muốn hoàn tác
7. Click **"Save"** để lưu ảnh

## 📋 Yêu cầu hệ thống

- Python 3.x
- Pillow >= 10.0.0

## 📝 License

MIT License
