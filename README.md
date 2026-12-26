# Hệ Thống Ôn Tập 20/80

Một trang web, nhiều môn. Mỗi môn có phòng luyện đề tự chấm, cẩm nang và sổ tay câu sai riêng.

Thêm đề hay thêm môn chỉ cần tải file chữ lên, không phải sửa mã. Cách làm nằm trong [HUONG-DAN.md](HUONG-DAN.md).

| Thư mục | Chứa gì |
|---|---|
| `du-lieu/` | Nội dung các môn. Đây là chỗ bạn thêm đề. |
| `mau/` | File mẫu để chép và câu lệnh nhờ Claude chuyển đề |
| `engine/` | Phần máy của trang web: đọc đề, vẽ đề, chấm điểm |
| `cong-cu/` | Lệnh kiểm tra mọi đề cùng lúc, dành cho người biết dùng Node |

Công thức toán hiển thị bằng [KaTeX](https://katex.org) 0.19.2 (giấy phép MIT, kèm trong `engine/katex/LICENSE.txt`).
