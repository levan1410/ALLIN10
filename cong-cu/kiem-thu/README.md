# Kiểm tra web trong Chrome

Cần Python 3.11 trở lên, Playwright cho Python và Google Chrome. Đây là công cụ dành cho người phát triển. Web vẫn chạy trực tiếp trên GitHub Pages.

Từ thư mục gốc, chạy `python -m pip install playwright` nếu máy chưa có Playwright. Sau đó chạy `python cong-cu/kiem-thu/chay.py`. Có thể đặt biến môi trường `CHROME` thành `chromium` nếu đã cài trình duyệt đó qua Playwright.

Bộ chạy mở máy chủ chỉ trên 127.0.0.1 và bốn Chrome không giao diện, chia nhau mọi ca ở 390 × 844 và 1440 × 960, dùng giờ Việt Nam. Mỗi ca có vùng nhớ tạm riêng nên chạy cùng lúc không ảnh hưởng nhau. Máy ít RAM thì thêm `--luong 2`. Đang sửa một chỗ thì chạy riêng vài ca, ví dụ `--ca 10 19`, rồi chạy lại cả bộ trước khi gửi. Các thao tác xóa và khôi phục chỉ tác động tới hồ sơ thử. Thử video bằng phản hồi mô phỏng để không cần tài khoản hoặc link lớp thật.

- `trang_lo_trinh_1` đến `_7` theo mọi liên kết bài và đề của từng lộ trình, xem bố cục cả lúc chưa làm lẫn lúc lời giải đã mở. `trang_khac` mở lịch thi, trang nạp và mẫu.
- `test_00` giữ các thao tác gốc. `01–04` kiểm công việc hằng ngày, mốc ôn, kế hoạch và đồng hồ.
- `05–09` kiểm nhúng, bố cục, ghi chú theo phút, cửa sổ riêng và xử lý URL.
- `10–14` kiểm giao diện câu hỏi nhanh bằng mẫu, thẻ, tìm kiếm, ghi chú và bảng tra cứu.
- `15–19` kiểm thống kê, sổ điểm, báo cáo một trang, ngoại tuyến và bản sao lưu chung.
- `20` kiểm thêm phím kí hiệu, bản đồ câu, in, điểm cao và toàn bộ vòng luyện lại câu sai.
- `21` kiểm bàn học, việc hẹn ngày mai, ưu tiên, hoàn thành, sao lưu, xóa và đồng hồ tròn.
- `22` kiểm câu hỏi nhanh làm sai vào sổ câu sai, ôn đúng thì gỡ, xóa và sao lưu.
- `23` kiểm xin giữ dữ liệu, nhắc sao lưu đúng ngày, và dữ liệu cùng tệp sao lưu của bản cũ nạp vào không mất gì.

Sửa bất kì tệp `.js` hay `.css` nào trong `engine/` thì chạy `node cong-cu/dong-dau.js` để đổi dấu `?v=` ở hai trang HTML. Quên bước này thì `node cong-cu/kiem-tra.js` báo lỗi.

Nếu ca nào lỗi, đọc tên ca, địa chỉ và lỗi ở cuối đầu ra. Chỉ khi có dòng **ĐẠT cả hai bề ngang** và mã thoát 0 mới tính là đạt. Ảnh trong thư mục `anh` chụp từ hồ sơ trống. Kiểm tra kích thước bằng Chrome không thay thế thử cài trực tiếp trên điện thoại.
