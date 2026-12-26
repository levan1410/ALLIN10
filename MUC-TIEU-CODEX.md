# Mục tiêu: hoàn thiện web ôn tập ALLIN10

Kho: https://github.com/levan1410/ALLIN10
Web đang chạy: https://levan1410.github.io/ALLIN10/

## 1. Kết quả cần đạt

Học sinh lớp 12 cần học lại từ gốc, hợp với bài ngắn hơn video dài, mở web mỗi ngày là biết ngay hôm nay học gì, học từng bài ngắn, xem video ngay cạnh bài, làm bài có gợi ý, rồi được nhắc ôn lại đúng lúc.

Công việc chỉ được coi là xong khi MỌI ô trong mục 5 và mục 6 đã tích, và mọi điều kiện ở mục 8 đều có bằng chứng.

## 2. Đọc trước khi làm

1. `README.md`, `HUONG-DAN.md`, mọi file trong `mau/`
2. Toàn bộ `engine/*.js`, `engine/giao-dien.css`, `index.html`, `nap-de.html` (không cần đọc `engine/katex/`)
3. `cong-cu/kiem-tra.js`: chạy `node cong-cu/kiem-tra.js` và ghi lại kết quả ban đầu
4. Mở web bằng máy chủ tĩnh trên máy, đi qua mọi trang, ghi danh sách tính năng đang có vào `TIEN-DO.md`. Danh sách này là mốc để so khi kiểm tra lại

## 3. Quy tắc không được phá

- **Nhánh:** làm trên nhánh `codex-nang-cap`. KHÔNG đẩy thẳng lên `main`, không tự gộp. Có người khác đang nạp bài học trên `main`, nên trước mỗi giai đoạn hãy lấy `main` mới nhất gộp vào nhánh này
- **File nội dung:** không sửa, không xóa file có sẵn trong `du-lieu/`, trừ khi gặp lỗi chính tả hay đáp án sai rõ ràng, và phải ghi vào `TIEN-DO.md`
- **Tiến độ người dùng:** giữ nguyên các khóa localStorage đang có (`ontap.mon.*`, `ontap.nen`, `ontap.lich-thi`, `ontap.che-cong-thuc`) và cấu trúc bên trong. Cần dữ liệu mới thì tạo khóa mới bắt đầu bằng `ontap.`
- **Sao lưu:** mọi khóa mới phải có trong file sao lưu JSON (`engine/sao-luu.js`), và file sao lưu cũ vẫn khôi phục được
- **Công nghệ:** HTML, CSS, JavaScript thuần, chạy trên GitHub Pages. Không framework, không bước build, không thư viện ngoài, không máy chủ, không theo dõi người dùng
- **Đường dẫn:** các địa chỉ dạng `#toan-12`, `#lich-thi`, `#vat-li-12--de-3` vẫn phải chạy
- **Giao diện:** giữ màu, phông chữ, chế độ sáng và tối hiện có. Dùng tốt ở bề ngang 390 px và 1440 px
- **Riêng tư:** kho này công khai. Không ghi tên, trường, điểm số, link lớp học hay mật khẩu của bất kỳ ai vào mã nguồn, dữ liệu, tên nhánh, commit hay pull request
- **Không làm đợt này:** soạn đề thi mới, tài khoản đăng nhập, đồng bộ nhiều máy

## 4. Cách làm việc

1. Làm lần lượt từng ô, theo đúng thứ tự. Xong một ô mới sang ô kế tiếp
2. Mỗi ô: viết mã, tự kiểm tra bằng trình duyệt thật ở hai bề ngang, chạy lại toàn bộ kiểm tra cũ, rồi commit riêng
3. Sau mỗi ô, cập nhật `TIEN-DO.md`: đã làm gì, kiểm tra bằng cách nào, kết quả, còn vướng gì. Khi phiên bị ngắt, đọc file này để làm tiếp, không làm lại từ đầu
4. Kiểm tra bị lỗi thì tìm nguyên nhân gốc rồi sửa. Không xóa hay nới lỏng bài kiểm tra để cho qua
5. Vướng một ô sau 3 cách thử khác nhau: ghi lý do vào `TIEN-DO.md`, để ô đó chưa tích, làm ô kế tiếp
6. Việc nhỏ thì tự quyết theo hướng đơn giản nhất cho học sinh và ghi lại. Chỉ dừng để hỏi khi phải xóa dữ liệu, tốn tiền, hoặc phải phá quy tắc ở mục 3

## 5. Phần A: tính năng

### Giai đoạn A1: học hằng ngày
- [x] **Hôm nay học gì:** ở đầu trang chủ, tối đa 3 việc: 1 bài mới theo lộ trình, 1 bài cần ôn, 5 câu từ sổ câu sai. Bấm vào là tới đúng chỗ. Chưa có dữ liệu thì gợi ý bài đầu tiên
- [x] **Nhắc ôn lại:** bài đã học được nhắc lại sau 2, 7, 21 ngày. Có nút "Còn nhớ" (sang mốc sau) và "Quên rồi" (về mốc 2 ngày). Ngày tính theo giờ trên máy, không dùng UTC
- [x] **Kế hoạch của em:** chọn môn ưu tiên, số phút mỗi ngày (30, 60, 90), ngày nghỉ trong tuần. Web chia bài còn lại tới ngày thi lấy từ `du-lieu/lich-thi.txt`, trễ thì tự chia lại, không báo lỗi trách móc
- [x] **Đồng hồ học:** 25 phút học, 5 phút nghỉ, có dừng và tiếp tục. Hiện số ngày đã học trong tuần

### Giai đoạn A2: video và lớp học online
- [x] **Video cạnh bài:** mỗi bài có nút "Thêm video", dán link và đặt tên. YouTube phát bằng `youtube-nocookie.com`, video Google Drive phát bằng trang `/preview`
- [x] **Khung video:** máy tính có hai kiểu: khung nổi (kéo được, 3 cỡ, thu gọn) và chia đôi màn hình. Điện thoại ghim video ở trên. Cuộn trang hay chuyển bài thì video vẫn chạy
- [x] **Học theo đoạn:** đặt phút bắt đầu và kết thúc, ghi chú theo phút. Với YouTube bấm vào ghi chú thì tua tới đúng phút, có tốc độ 1x, 1,25x, 1,5x
- [x] **Lớp học online:** danh sách các trang học đã lưu, thêm, sửa, xóa, sắp xếp. Trang cần đăng nhập thì chỉ có nút "Mở cạnh bài học" mở cửa sổ nhỏ bên phải. Không nhúng, không vượt chặn nhúng, không có ô mật khẩu
- [x] **An toàn link:** chỉ nhận `https`. Chữ người dùng nhập luôn hiện dưới dạng văn bản. Link có `pwd=`, `token=`, `password=` thì hiện lời nhắc trước khi lưu. Link chỉ lưu trong máy

### Giai đoạn A3: nhớ lâu hơn
- [x] **Câu hỏi nhanh cuối bài:** 3 đến 5 câu tự chấm. Thêm mục `[CÂU HỎI NHANH]` vào định dạng `cam-nang.txt`, có mẫu trong `mau/`, có hướng dẫn, có kiểm tra trong `cong-cu/kiem-tra.js`. Bài chưa có câu hỏi thì không hiện gì
- [x] **Thẻ ghi nhớ:** tạo thẻ từ mục "Cần nhớ" và công thức của bài, lật thẻ, chia "đã thuộc" và "chưa thuộc"
- [x] **Tìm kiếm:** tìm trong mọi môn, gõ có dấu hay không dấu đều ra, kết quả dẫn tới đúng bài
- [x] **Ghi chú và tô đậm:** ngay trong bài, có trang gom mọi ghi chú theo môn
- [x] **Bảng công thức:** mỗi môn một trang tra nhanh, lấy từ bài học, in được ra giấy

### Giai đoạn A4: biết mình ở đâu
- [x] **Thống kê:** đúng sai theo môn, chương, dạng bài. Chỉ ra 3 chỗ yếu nhất kèm link bài cần học lại
- [x] **Sổ điểm thi thử:** tự nhập điểm từng môn theo ngày, vẽ đường tiến bộ, so với mốc do người dùng tự đặt. Không ghi sẵn điểm chuẩn nào vào mã
- [x] **Báo cáo tuần:** một trang ngắn in được: số ngày học, bài đã xong, chỗ còn yếu. Tạo ngay trên máy, không gửi đi đâu
- [x] **Cài lên điện thoại:** thêm vào màn hình chính và học được khi mất mạng. Khi web có bản mới thì phải nhận bản mới, không kẹt bản cũ

## 6. Phần B: nội dung còn thiếu

> Cập nhật phạm vi theo yêu cầu mới của chủ kho. Chỉ sửa web và tính năng. Tạm để riêng phần B và việc kiểm tra nội dung ở ô đầu mục 8. Các ô ngoài phạm vi được giữ nguyên để tiện xem lại.

Bắt đầu phần này sau khi xong phần A. Viết vào thư mục mới `ban-soan/`, KHÔNG đặt vào `du-lieu/`, vì cần người xem lại trước khi đăng. Sửa `cong-cu/kiem-tra.js` để nhận thêm tham số thư mục, ví dụ `node cong-cu/kiem-tra.js ban-soan`.

Thứ tự:
- [ ] **Toán nền, Chương I, từ Bài 1.3 tới Bài 1.32.** Bài 1.1 (cộng trừ số âm, bỏ ngoặc) và 1.2 (nhân chia số âm, lũy thừa, thứ tự phép tính) đã có. Các bài còn lại: phân số; biến đổi biểu thức và hằng đẳng thức; phương trình bậc nhất; phương trình bậc hai; tập xác định và cách đọc khoảng, đoạn; xét dấu; đọc đồ thị; giới hạn; đạo hàm; quy tắc đạo hàm; đơn điệu (3 bài); cực trị (2 bài); giá trị lớn nhất, nhỏ nhất (3 bài); tiệm cận (3 bài); khảo sát và đọc đồ thị (4 bài); ứng dụng thực tế (3 bài); ôn tập (2 bài)
- [ ] **Toán nền, Chương II tới VI:** vectơ và hệ tọa độ trong không gian; số đặc trưng đo mức độ phân tán; nguyên hàm và tích phân; phương pháp tọa độ trong không gian; xác suất có điều kiện. Mỗi chương mở đầu bằng phần lấy lại gốc lớp dưới
- [ ] **Câu hỏi nhanh** cho mọi bài Toán, Vật lí, Tin học đang có, để ở `ban-soan/cau-hoi-nhanh/`

Cách viết Toán nền, theo đúng mẫu `mau/nen-mau.txt`:
- Mỗi bài một ý. Câu ngắn, lời đơn giản, giải thích mọi kí hiệu ở lần gặp đầu tiên
- 3 ví dụ mẫu từ rất dễ tới vừa, viết đủ từng bước và lý do
- 10 câu luyện tập: 4 rất dễ, 4 dễ, 2 vừa. Mỗi câu có 2 gợi ý, đáp án, lời giải, và mục "Nếu sai" chỉ về bài cần xem lại
- Không viết "tương tự", "dễ thấy" hay bỏ bước. Hết sức thì dừng ở cuối một bài trọn vẹn
- Tự viết, không chép nguyên văn sách giáo khoa, đề thi hay tài liệu có bản quyền
- Tính lại MỌI đáp án số bằng một đoạn mã riêng, độc lập với lời giải. Lưu mã vào `ban-soan/kiem-chung/` và ghi số câu đã kiểm vào `TIEN-DO.md`. Đáp án không kiểm được bằng mã thì ghi rõ tên câu

## 7. Kiểm tra tự động

Viết bộ kiểm tra trình duyệt trong `cong-cu/kiem-thu/` (được dùng công cụ như Playwright khi phát triển, nhưng trang web không được phụ thuộc vào nó). Tối thiểu phải có:
- Mở mọi trang, mọi môn ở 390 px và 1440 px: không lỗi console, không tràn ngang, không ảnh hỏng
- Tính năng cũ còn chạy: đánh dấu đã học, làm và chấm đề, sổ câu sai, luyện lại câu sai, gạch đáp án, che công thức, bài tập có gợi ý, Lịch thi và danh sách việc cần làm, sáng và tối
- Nạp dữ liệu localStorage của bản cũ rồi mở bản mới: tiến độ còn nguyên
- Sao lưu, xóa sạch, khôi phục: mọi thứ trở lại đúng, kể cả dữ liệu mới
- Đổi giờ máy sang UTC+7 lúc 0 giờ 30: ngày ôn và số ngày học vẫn đúng

## 8. Điều kiện hoàn thành

- [ ] `node cong-cu/kiem-tra.js` không có lỗi, với cả `du-lieu` và `ban-soan`
- [x] Toàn bộ kiểm tra ở mục 7 đều đạt, có kết quả chạy lần cuối trong `TIEN-DO.md`
- [x] Đối chiếu từng dòng danh sách tính năng ghi ở mục 2: không mất tính năng nào
- [ ] `HUONG-DAN.md` có hướng dẫn cho từng tính năng mới, viết cho người không biết lập trình
- [ ] Mở một pull request từ `codex-nang-cap` vào `main`, liệt kê tính năng mới, ảnh chụp máy tính và điện thoại, việc chưa xong và lý do. KHÔNG tự gộp

Khi dừng vì hết hạn mức hoặc bị vướng: báo trung thực ô nào xong, ô nào chưa, bước kế tiếp là gì. Không báo hoàn thành khi còn ô chưa tích.
