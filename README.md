# Đồ án Quản lý Cơ sở dữ liệu Đa phương tiện - Chương 6

## Giới thiệu
Chương 6 áp dụng kỹ thuật **Mạng ngữ nghĩa và Sự kế thừa (Semantic Network & Inheritance)**.
Phần này tích hợp cơ chế kế thừa đa lớp vào trong đối tượng đa phương tiện (Video, Scene, Clip) để quản lý metadata. Xung đột được tự động giải quyết dựa trên các chính sách:
- **Lexicographic** (Từ điển)
- **Recency** (Gần nhất)
- **Priority** (Ưu tiên)
- **Specificity** (Chuyên biệt hóa - Tìm con đường có chung tổ tiên nhưng chuyên biệt nhất)

## Hướng dẫn chạy
Yêu cầu thư viện: Python 3.x, Tkinter, `networkx`, `matplotlib`.

```bash
pip install networkx matplotlib
python btchuong6.py
```
