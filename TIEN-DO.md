# Tiến độ ALLIN10

Nhánh làm việc `codex-nang-cap`. Mốc ban đầu `4409c30` trên main, 26/12/2026. Đã đọc trọn mục tiêu ở gốc (trùng tệp đính kèm), README, hướng dẫn, toàn bộ mẫu, mã máy, giao diện, hai trang HTML và bộ soát. Đã fetch và merge main trước A1, cùng phiên bản.

## Mốc đối chiếu trước khi sửa

`node cong-cu/kiem-tra.js` đạt, không lỗi. Vật lí có 10 đề, 280 câu. Toán có 1 đề, 20 câu và 2 bài nền, 20 câu luyện. Bốn môn khác chưa có đề. Đã duyệt bằng Chrome 159 qua HTTP cục bộ ở 390 × 844 và 1440 × 960, 249 bài của 7 lộ trình (45 Vật lí, 34 Toán, 2 Toán nền, 35 Tin, 34 Hóa, 33 Văn, 66 V-ACT), các trang đề và 4 kì thi, 4 mẫu trang nạp. Bản gốc có hai chỗ tràn trên điện thoại (mẹo Vật lí rộng 412 px, V-ACT bài 8 rộng 657 px), lỗi tải phông khi mất mạng và lỗi console 404 do dò file chưa xuất bản. Không có hình hỏng.

| Mã | Tính năng cần giữ | Đối chiếu cuối |
|---|---|---|
| C1 | Trang chủ, đổi môn, tiến độ, tiếp tục bài đang học, lộ trình và từng chặng, địa chỉ cũ | Đạt · cac_trang, 00, 01, 03, 12 |
| C2 | Mục lục, bài trước và sau, đánh dấu và bỏ dấu, ví dụ mở lời giải, công thức, hình, mã và bảng | Đạt · cac_trang, 00, 06, 13 |
| C3 | Toán nền, đi tới từng mục, mở từng bước, bàn phím kí hiệu, hai gợi ý, chấm, sửa sai và làm lại | Đạt · 00, 20 (phím kí hiệu) |
| C4 | Che công thức bằng nút hoặc H, lật từng ô, che lại, cẩm nang và bảng so sánh | Đạt · 00, 14 |
| C5 | Tự tìm đề, chuyển đề, bản đồ câu, luyện tức thì, chọn bằng phím, gạch và bỏ gạch, Đúng/Sai, đáp số và tự luận | Đạt · cac_trang, 00, 01, 20 (tự luận ở mẫu nạp) |
| C6 | Thi thử, đặt lại giờ, nộp, kết quả từng phần, điểm cao, làm lại, in đề | Đạt · 00, 20 (gọi in và tạo PDF) |
| C7 | Sổ sai, lọc, mở lại, xóa, luyện lại ngay hoặc chấm cuối, tùy chọn gỡ và ôn tiếp | Đạt · 00, 01, 20 (mở lại, gỡ và ôn tiếp) |
| C8 | Lịch thi, đếm ngược, chi tiết, nguồn, liên kết môn, danh sách việc và dấu tích | Đạt · cac_trang, 00, 03 |
| C9 | Sáng/tối, giữ tiến độ cũ, sao lưu, gộp, thay hẳn, từ chối file hỏng | Đạt · 00, 02, 09, 19 |
| C10 | Nạp nội dung, mẫu, dán/đọc file, chỉ lỗi, xem trước, ẩn đáp án, tải xuống, thêm môn, đường dẫn GitHub | Đạt · cac_trang, 00, 10 |

## Cách đọc nhật ký

Mỗi dòng “đạt bộ cũ” ghi nhận đã chạy lại `node cong-cu/kiem-tra.js`, `python cong-cu/kiem-thu/chay.py` (Chrome thật ở cả hai cỡ, múi giờ Việt Nam, mọi bài đang đăng, mọi đề, lịch, mẫu, kiểm tra console, hình, chiều rộng, thao tác cũ và toàn bộ ca đã thêm). Từ phần B chạy thêm bộ soát bản soạn và mã tính độc lập. Dữ liệu thử nằm trong hồ sơ trình duyệt tạm, không dùng dữ liệu cá nhân.


### Kiểm tra trước A1

- Sửa lưới mẹo và công thức dài, giữ phông gốc ngay trong web kèm giấy phép OFL. Khi dò đề, chương chưa xuất bản, Service Worker trả kết quả trống cho đúng yêu cầu dò bị 404, vẫn báo lỗi file bắt buộc. Không thay đổi cách nạp bài.
- Lần bấm gợi ý đầu có thể trượt vì nút nhận focus làm bật bàn phím. Đã sửa để chỉ bật khi chọn ô nhập.
- Chạy lại Node và Chrome 390/1440 trong 18,5 giây cho phần trình duyệt. Đạt kiểm tra trang và thao tác `test_00_cu`, không lỗi console, hình hay tràn ngang. Không sửa nội dung đang đăng.

### A1.1 · Hôm nay học gì

Ưu tiên lộ trình đang dở, mặc định bài đầu Toán nền. Dùng thời điểm học để tìm bài đã qua hai ngày. Ghép tối đa 5 câu gần nhất từ nhiều môn, chấm và gỡ đúng sổ. `test_01_hom_nay` thử hồ sơ trống, đủ ba việc và 7 câu từ hai môn. Đạt bộ cũ và ca mới ở 390/1440 px (19,5 giây cho Chrome). Không còn vướng ở ô này.

### A1.2 · Nhắc ôn lại theo ngày địa phương

Mốc 2/7/21 tính từ ngày học. Ôn muộn thì dời những mốc sau theo số ngày trễ, quên thì hẹn lại sau 2 ngày. `ontap.on-lai` vào sao lưu v3, đọc được v2. `test_02_on` mô phỏng 00:30 UTC+7, xác nhận cả ba mốc, quên, bỏ dấu, khôi phục JSON và nạp localStorage cũ. Phát hiện khi đóng tab có thể ghi đè dữ liệu vừa khôi phục, đã chặn và kiểm lại. Thử gộp riêng bằng Node giữ đúng bản ghi mới hơn. Đạt bộ cũ và ca mới ở 390/1440 px (23,5 giây cho Chrome). Không còn vướng ở ô này.

### A1.3 · Kế hoạch của em

Chọn một môn ưu tiên và thời lượng, lịch nghỉ, mốc thi có ngày từ lịch công bố trên web. Chia đều các bài còn lại trước ngày thi, tính lại khi mở, tạm chia 7 ngày nếu chưa có mốc. `test_03_ke_hoach` kiểm 35 bài qua 4 buổi rồi 2 buổi, ngày nghỉ, hết mốc, liên kết, khôi phục `ontap.ke-hoach`. Đạt bộ cũ và ca mới ở 390/1440 px (26,6 giây cho Chrome). Không còn vướng ở ô này.

### A1.4 · Đồng hồ học và số ngày trong tuần

Đồng hồ học chạy riêng, lưu hạn, tạm dừng, tiếp tục, tự nghỉ 5 phút sau 25 phút rồi đợi bắt đầu. Đếm ngày từ thứ Hai, gồm dấu học cũ. `test_04_dong_ho` đổi giờ Chrome qua lúc nghỉ, tải lại, chuyển tuần UTC+7 lúc 00:30 và kiểm sao lưu `ontap.dong-ho`, `ontap.ngay-hoc`. Đạt bộ cũ và ca mới ở 390/1440 px (29,9 giây cho Chrome). Không còn vướng ở ô này.

### A2.1 · Video cạnh bài

Đã fetch và merge main `4409c30` trước A2. Thêm, đặt tên, mở và xóa theo bài thường hoặc nền. `test_05_video` kiểm iframe bằng phản hồi thử UTF-8, YouTube không cookie, Drive `/preview`, chỉ kết nối khi bấm xem, sao lưu `ontap.video`. Chrome còn tải được khung minh họa thật của YouTube Developers. Không dùng video Drive riêng của học sinh, quyền xem tùy nhà cung cấp. Đạt bộ cũ và ca mới ở 390/1440 px (34,4 giây cho Chrome). Không còn vướng ở ô này.

### A2.2 · Khung video

`test_06_khung` kiểm ba cỡ, kéo, chia đôi, ghim điện thoại, cuộn, thu/mở và chuyển bài vẫn cùng iframe. Kiểm thêm với video minh họa thật của YouTube Developers trên Chrome 1440 px, thời gian phát tăng từ 1,83 đến 3,90 giây qua lúc chuyển bài, trạng thái phát không bị tạm dừng. Đạt bộ cũ và ca mới ở 390/1440 px (36,5 giây cho Chrome). Không còn vướng ở ô này.

### A2.3 · Học theo đoạn và ghi chú theo phút

Dùng mốc phút:giây cho hai loại video, tua và đổi tốc độ trực tiếp trên YouTube. Drive có ghi chú và mốc để tự kéo. `test_07_doan` kiểm đầu/cuối, 3 tốc độ, ghi chú dạng chữ và JSON. Thử thêm video YouTube Developers thật trên Chrome, tua 42 giây chạy tới 45,58 ở 1,5×, đoạn 12–19 giây dừng ở 19,004 giây. Đạt bộ cũ và ca mới ở 390/1440 px (39,2 giây cho Chrome). Không còn vướng ở ô này.

### A2.4 · Lớp học online

Mọi trang lớp học đều mở riêng với `noopener,noreferrer`, không nhúng hay nhận mật khẩu. `test_08_lop` xác nhận thêm, đổi thứ tự, sửa, tải lại, xóa, khôi phục `ontap.lop` và mở cửa sổ thật bằng link thử, không có `opener`. Trình duyệt quyết định vị trí cuối cùng của cửa sổ. Đạt bộ cũ và ca mới ở 390/1440 px (37,8 giây cho Chrome). Không còn vướng ở ô này.

### A2.5 · An toàn đường dẫn và chữ nhập

Chỉ nhận HTTPS, tên/ghi chú hiện dạng chữ. Cảnh báo trước khi lưu và khôi phục địa chỉ có thể chứa mã riêng, kể cả chuỗi được mã hóa. `test_09_link` thử hủy/đồng ý, URL giả, thẻ HTML, file có link sai và xác nhận không gửi yêu cầu ngoài khi lưu. Đạt bộ cũ và ca mới ở 390/1440 px (40,7 giây cho Chrome). Không còn vướng ở ô này.

### A3.1 · Câu hỏi nhanh cuối bài

Đã fetch và merge main `4409c30` trước A3. Bộ đọc nhận 3–5 câu kèm giải thích, mẫu và hướng dẫn có thể thử ở trang nạp. Node kiểm mẫu lẫn nội dung. `test_10_nhanh` dùng mẫu trong hồ sơ thử, kiểm thiếu đáp án, ẩn bài không có câu, đúng/sai, làm lại, tải lại, sao lưu `ontap.nhanh`. Đạt bộ cũ và ca mới ở 390/1440 px (42,7 giây cho Chrome). Không còn vướng ở ô này.

### A3.2 · Thẻ ghi nhớ

Trích Cần nhớ, bảng và công thức lý thuyết. Đã sửa trùng thẻ và dấu gạch đứng trong công thức. Duyệt thêm hai mặt 1.454 thẻ bằng Chrome và KaTeX, không có lỗi công thức. `test_11_the` kiểm lật, phân nhóm, lọc và khôi phục `ontap.the`. Đạt bộ cũ và ca mới ở 390/1440 px (45,4 giây cho Chrome). Không còn vướng ở ô này.

### A3.3 · Tìm bài trong mọi môn

Tìm cả nội dung lẫn tiêu đề, lọc môn, giữ truy vấn khi quay lại trong phiên mở. `test_12_tim` đối chiếu chữ có dấu, không dấu và dấu tổ hợp, thử đủ sáu môn và liên kết thẳng đến bài. Gõ “dao ham” ở 390 px trả 65 bài trên dữ liệu hiện tại. Đạt bộ cũ và ca mới ở 390/1440 px (47,0 giây cho Chrome). Không còn vướng ở ô này.

### A3.4 · Ghi chú và tô đậm

Lưu riêng lời nhắc và đoạn chữ trong `ontap.ghi-chu`. Chỉ đánh dấu trong phần đọc, bỏ qua công thức và điều khiển. Giữ lời nhắc nếu đoạn gốc thay đổi. `test_13_ghi` chọn cả phần mở đầu, thử sửa, xóa, hai môn, liên kết ngược, chữ có dấu HTML và khôi phục chính xác. Đạt bộ cũ và ca mới ở 390/1440 px (50,0 giây cho Chrome). Không còn vướng ở ô này.

### A3.5 · Bảng công thức tra nhanh và in theo môn

Lấy trực tiếp lý thuyết từ từng bài, giữ liên kết ngược, lọc rồi in. Tin có mẫu cú pháp, Văn có khung trả lời vì hai môn chưa dùng công thức toán. `test_14_cong_thuc` mở 1.403 mục, tạo đủ 6 bản PDF A4 ở từng cỡ. Thử thêm vùng in 700 px, số mục tràn bằng 0. Đạt bộ cũ và ca mới ở 390/1440 px (60,9 giây cho Chrome). Không còn vướng ở ô này.

### A4.1 · Thống kê và ba bài cần ôn

Đã fetch và merge main `4409c30` trước A4. Mỗi câu tính một lần, ưu tiên lần luyện lại trong `ontap.luyen-lai`. Xếp bài theo tỉ lệ sai, sau đó số sai. `test_15_thong_ke` kiểm 20 câu Toán theo nhãn bài, các bộ lọc, mở bài và sao lưu. Kiểm thêm 280 câu Vật lí có gợi ý theo nhãn chương và từ khóa. Đã chờ trang tải trọn để tránh ngắt yêu cầu khi kiểm thử. Đạt bộ cũ và ca mới ở 390/1440 px (62,7 giây cho Chrome). Không còn vướng ở ô này.

### A4.2 · Sổ điểm thi thử theo ngày

Mỗi môn một điểm mỗi ngày theo thang 10, xác nhận trước khi thay. Mốc tự chọn, không có mốc mặc định. `test_16_diem` kiểm từ chối số ngoài thang, ngày đảo thứ tự, nét đứt SVG, so sánh, đổi môn, sửa, xóa và sao lưu `ontap.diem`. Đạt bộ cũ và ca mới ở 390/1440 px (65,9 giây cho Chrome). Không còn vướng ở ô này.

### A4.3 · Báo cáo tuần trên thiết bị

Từ thứ Hai đến nay, tổng bài từng môn, bốn bài gần nhất và điểm yếu còn tồn tại. `test_17_tuan` đặt 00:30 UTC+7, thử 9 bài gồm 1 bài tuần trước, 2 ngày học, 3 chỗ yếu, xuất đúng 1 trang A4. Đạt bộ cũ và ca mới ở 390/1440 px (68,6 giây cho Chrome). Không còn vướng ở ô này.

### A4.4 · Cài trên điện thoại và học ngoại tuyến

Manifest, biểu tượng và kho riêng theo thư mục. Tải chủ động để tiết kiệm dữ liệu, ưu tiên bản mạng khi mở lại. `test_18_cai` kiểm 132 tệp, hình, chế độ mất mạng rồi thay bản cũ. Kiểm thêm đề Vật lí dưới /ALLIN10/ ngoại tuyến. Đã thử Chrome theo chiều rộng điện thoại, chưa cài trực tiếp trên thiết bị iOS hay Android. Đạt bộ cũ và ca mới ở 390/1440 px (71,3 giây cho Chrome). Không còn vướng ở ô này.

### B1 · Toán nền 1.3 đến 1.32 và bộ kiểm chứng

Đã đồng bộ main `4409c30` trước B1. 30 bài, tính lại đủ 420 kết quả gồm 90 ví dụ, 30 tự làm và 300 câu luyện. Không còn đáp án số chưa kiểm. `test_19_ban_soan` chấm từng câu trong trang nạp, mở gợi ý và lời giải. Dùng dạng luyện lặp thay dữ kiện và thêm nhận diện sai lệch ở mức vừa. Đã bắt và sửa trùng chu vi ở 1.28. Mã kiểm số không thay cho duyệt lập luận. Đạt bộ cũ và ca mới ở 390/1440 px (100,7 giây cho Chrome). Không còn vướng ở ô này.

### Cập nhật phạm vi sau B1

Chủ kho chỉ yêu cầu web và tính năng, bỏ khâu soạn và kiểm tra nội dung. Đã tách toàn bộ bản soạn khỏi thay đổi gửi duyệt, giữ riêng trên máy, không sửa dữ liệu đang đăng. Dòng B1 là lịch sử trước khi đổi phạm vi. Giữ trống ba ô phần B và ô kiểm nội dung ở mục 8. Từ mốc này chạy bộ kiểm tra web, không chạy bộ kiểm nội dung.

Sắp công cụ theo hai cột trên điện thoại và bốn cột trên máy tính, tăng vùng chạm và thử thêm sao lưu đồng thời 11 khóa bổ sung cùng khóa cũ. Chrome đạt cả hai cỡ trong 87,9 giây.

### 8.2 · Bằng chứng kiểm thử web

`python cong-cu/kiem-thu/chay.py` đạt `cac_trang` và 20 ca 00–19 ở từng cỡ. 249 bài, 7 lộ trình, 4 kì, các đề và 4 mẫu trang nạp. Gồm dữ liệu cũ, 00:30 UTC+7, sao lưu rồi xóa và khôi phục chung. Đã sửa cắt tên web ở đầu trang nhỏ. Ảnh thật và cách chạy trong `cong-cu/kiem-thu/`. Chrome 159 đạt 390 × 844 và 1440 × 960, 84,1 giây. Không có lỗi console, tràn ngang trang hoặc hình hỏng.

### 8.3 · Đối chiếu C1–C10

Đã điền bằng chứng tại từng dòng trong bảng đầu tệp. `test_20_doi_chieu` kiểm bổ sung bàn phím kí hiệu, in đề, điểm cao, mở lại, xóa, hủy xóa và ôn tiếp. Không phát hiện mất tính năng trong danh sách. Chrome 159 đạt 390 × 844 và 1440 × 960, 77,7 giây. Không có lỗi console, tràn ngang trang hoặc hình hỏng.

### 8.4 · Hướng dẫn cho học sinh

Rà từng ô A1–A4 với mục 6, 8–12 của `HUONG-DAN.md`, thêm mục lục riêng, giải thích tệp sao lưu có đường dẫn riêng, thao tác chọn tốc độ, cài đặt và tải lại. Đã chạy lại toàn bộ 21 ca và duyệt trang. Chrome 159 đạt 390 × 844 và 1440 × 960, 77,7 giây. Không có lỗi console, tràn ngang trang hoặc hình hỏng.

### 8.5 · Mở PR #1 để chủ kho duyệt

[PR #1](https://github.com/levan1410/ALLIN10/pull/1) từ codex-nang-cap vào main, đang mở, không đặt tự gộp. Đã kiểm tra GitHub có 4 ảnh và không có khác biệt ở du-lieu hay ban-soan. Đã lấy main trước khi mở PR, mốc 4409c30.

Lần chạy web cuối bằng `python cong-cu/kiem-thu/chay.py` đạt 22/22 lượt mỗi cỡ (duyệt trang và 21 ca 00–20). Mỗi cỡ có 249 bài, 7 lộ trình, 4 kì, toàn bộ đề, 4 mẫu, 6 bản in tra cứu, một bản báo cáo tuần, kiểm ngoại tuyến 132 tệp, 11 khóa mới cùng dữ liệu cũ. [Kết quả theo ca](cong-cu/kiem-thu/lan-cuoi.txt). Chrome 159 đạt 390 × 844 và 1440 × 960, 74,3 giây. Không có lỗi console, tràn ngang trang hoặc hình hỏng.

### Bàn học Focus

Đã đồng bộ main e5cee16 trước khi sửa. Giữ lộ trình ở giữa, thêm thanh công cụ, danh sách việc hôm nay, ngày mai, ưu tiên, đã xong và đồng hồ tròn dùng chung phiên học. Điện thoại dùng bố cục dọc. Không kết nối kho dữ liệu của tiện ích. Khóa ontap.viec được sao lưu. Chrome 390 và 1440 px đạt 23/23 lượt mỗi cỡ trong 87,3 giây gồm test_21_ban_hoc, thử ngoại tuyến 133 tệp, không tràn trang, không lỗi console. Xem ảnh và lan-cuoi.txt trong cong-cu/kiem-thu.

### Gói 1 · Giữ tiến độ và biến câu đọc thành câu tự chấm

Mở đầu kế hoạch ôn ba kì thi 2027, từ main 1ebcaa2.

- **Nội dung:** 165 câu tự luyện chỉ để đọc của Hóa, Văn, V-ACT nay web chấm được: 130 câu hỏi nhanh ở cuối 26 bài, 20 câu từ vựng và 15 câu Hóa thành hai bài luyện mới. Đã đọc soát lại 165 đáp án và tính lại các câu số của Hóa. Một chương trình riêng so từng câu với main: đề, lựa chọn, đáp án, lời giải khớp hết, trừ một đề Văn cố ý viết lại cho rõ. Ở Văn, đáp án cũ dồn vào B (24/40) và không câu nào D, nên đã chia đều vị trí. Câu có lời giải nhắc chữ A, B, C, D thì giữ chỗ cũ.
- **Sổ câu sai:** câu hỏi nhanh làm sai được ghi vào `ontap.sai-nhanh`, hiện chung với câu trong đề ở trang chủ, sổ của môn và đề ôn. Chỉ ôn lại đúng trong sổ mới gỡ.
- **Chống mất tiến độ:** xin trình duyệt giữ dữ liệu từ lần học đầu tiên. Nhắc sao lưu từ ngày học thứ hai, rồi mỗi 7 ngày có học thêm. Ngày sao lưu nằm ở `ontap.sao-luu` và đi theo tệp. Trang Học ngoại tuyến dặn sao lưu trước khi cài trên iPhone.
- **Sửa kèm:** công thức dài trong lựa chọn và lời giải làm trang tràn ngang trên điện thoại, nay cuộn trong khung. Bộ duyệt trang giờ xem cả lúc lời giải đã mở.
- **Công cụ:** `node cong-cu/dong-dau.js` đổi dấu `?v=`, `kiem-tra.js` báo lỗi khi quên. Ca kiểm thử chạy song song trên bốn Chrome.

`kiem-tra.js` không lỗi. Chrome 159.0.8154.113 đạt 64/64 lượt ở 390 và 1440 px trong 72,8 giây, gồm `test_22_sai_nhanh`, `test_23_nhac_sao_luu`. Chưa thử trên iPhone và Android thật.
