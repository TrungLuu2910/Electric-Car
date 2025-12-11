# ⚡ Electric Car Route Finder

Ứng dụng web tìm đường tối ưu cho xe điện trong khu vực TP.HCM, sử dụng các thuật toán **A*** và **Uniform Cost Search (UCS)**, với hỗ trợ trạm sạc điện.

## 🎯 Tính năng chính

✅ **Tìm đường tối ưu**
- Sử dụng 2 thuật toán: A* và UCS
- Tính đến các trạm sạc điện trên đường
- Hiển thị trực quan trên bản đồ OpenStreetMap

✅ **Thông số xe**
- Mức tiêu thụ năng lượng (kWh/100km) - mặc định 16.3
- Pin hiện tại (%)
- Pin có thể sử dụng (%)
- Pin an toàn (%) - mặc định 20%

✅ **Tuỳ chọn ưu tiên**
- Quãng đường ngắn nhất
- Thời gian ít nhất
- Số lần sạc ít nhất

✅ **Hiển thị kết quả**
- Quãng đường (km)
- Số lần sạc
- Năng lượng cần thiết (kWh)

## 🛠️ Công nghệ sử dụng

- **Backend**: Python 3.8+ + Flask
- **Frontend**: HTML5 + CSS3 + JavaScript
- **Bản đồ**: LeafletJS + OpenStreetMap
- **Thuật toán**: A*, UCS (tự cài đặt)
- **Geocoding**: Nominatim API
- **Đồ thị**: OSMnx

## 🚀 Cách cài đặt

### 1. Clone repository
```bash
git clone https://github.com/TrungLuu2910/Electric-Car.git
cd Electric-Car
```

### 2. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### 3. Chạy ứng dụng
```bash
python app.py
```

Truy cập: **http://127.0.0.1:5000**

## 💡 Cách sử dụng

1. Nhập **điểm bắt đầu** và **điểm kết thúc**
2. Cấu hình thông số xe (mức tiêu thụ, pin, v.v.)
3. Chọn ưu tiên tối ưu
4. Nhấp **A-Star** hoặc **UCS**
5. Xem kết quả trên bản đồ

## 📂 Cấu trúc thư mục

```
Electric-Car/
├── app.py              # Flask app chính
├── algo.py            # Thuật toán A*, UCS
├── requirements.txt   # Dependencies
├── charging.txt       # Dữ liệu trạm sạc
├── README.md         # File này
├── templates/
│   └── index.html    # Giao diện
├── static/
│   └── script.js     # Frontend logic
└── cache/            # Cache dữ liệu
```

## 👨‍💻 Tác giả

**TrungLuu2910** - [@GitHub](https://github.com/TrungLuu2910)

## 📝 License

MIT License - Tự do sử dụng cho mục đích học tập và thương mại

---

**Made with ❤️ for intelligent transportation**
