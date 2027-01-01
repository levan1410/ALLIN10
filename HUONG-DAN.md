# Hướng dẫn

**Nếu em đang ôn thi**, mở trang học rồi chọn thẻ đầu tiên dưới **Hôm nay học gì?**. Đọc xong, bấm **Đánh dấu đã học** ở cuối bài. Em không cần tài khoản GitHub.

- [Bắt đầu học, lên lịch và hẹn giờ](#8-học-mỗi-ngày)
- [Xem video và mở lớp học](#9-học-cùng-video)
- [Tìm bài, ghi chú, dùng thẻ và tra công thức](#10-ôn-kiến-thức)
- [Xem thống kê, nhập điểm và in báo cáo](#11-theo-dõi-tiến-bộ)
- [Cài trên điện thoại](#12-học-khi-mất-mạng)
- [Sao lưu và khôi phục](#6-các-nút-giúp-học)

**Nếu quản lý trang**, xem mục 1 đến 5 về cách đưa web và tài liệu lên GitHub.

## 1. Bật trang web (làm một lần)

1. Mở kho trên GitHub, bấm **Settings**.
2. Ở cột trái, bấm **Pages**.
3. Mục **Source**, chọn **Deploy from a branch**.
4. Mục **Branch**, chọn **main** và **/ (root)**, rồi bấm **Save**.
5. Chờ vài phút, có lúc tới 10 phút, rồi tải lại trang Pages. Địa chỉ web hiện ở đầu trang.

Ai có địa chỉ web đều xem được nội dung.

## 2. Thêm một đề

Đề là file chữ, tên theo số thứ tự: `de-11.txt`, `de-12.txt`... Trang web tự tìm thấy đề mới, không phải khai báo ở đâu.

1. Mở trang web, bấm **Nạp thêm nội dung** ở cuối trang.
2. Chọn môn, dán đề vào khung. Trang báo chỗ sai kèm số dòng và cho xem trước tờ đề.
3. Khi trang báo **File đúng mẫu**, bấm **Tải file về máy**.
4. Bấm **Mở chỗ tải lên**, kéo file vào trang GitHub vừa mở, bấm **Commit changes**.
5. Chờ vài phút rồi tải lại trang web.

Số thứ tự nên liền nhau. Muốn sửa một đề đã có, tải lên file cùng tên, file mới sẽ thay file cũ.

## 3. Thêm hình cho đề

1. Đặt tên hình không dấu, không cách, ví dụ `de-11-cau-5.png`.
2. Tải hình lên thư mục `hinh` của môn, ví dụ `du-lieu/vat-li-12/hinh`.
3. Trong đề, dưới nội dung câu hỏi, thêm một dòng: `Hình: de-11-cau-5.png`

## 4. Thêm một môn

1. Mở trang **Nạp thêm nội dung**, kéo xuống phần **Thêm môn mới**, gõ tên môn.
2. Làm theo ba bước trang viết sẵn: tạo file `mon.txt`, thêm một dòng vào `du-lieu/trang-web.txt`, tải đề đầu tiên.

Thư mục của một môn:

```
du-lieu/hoa-hoc-12/
  mon.txt         tên môn, kí hiệu, số phút
  cam-nang.txt    phần ôn kiến thức, mỗi [BÀI HỌC] là một bài trong lộ trình (hoặc chia nhỏ: chuong-1.txt, chuong-2.txt...)
  nen-1.txt       bài học từ gốc của Chương I, nen-2.txt của Chương II... có thể không cần
  meo-lam-de.txt  cẩm nang ngắn trong phần làm đề, có thể không cần
  de/de-01.txt    các đề
  hinh/           các hình
```

### Phần kiến thức (lộ trình) của môn

Viết trong file `cam-nang.txt`, theo mẫu `mau/cam-nang-mau.txt`. Kiểm tra trước ở trang **Nạp thêm nội dung**, chọn **Kiến thức**.

- `[BÀI HỌC]`: bài dài có đoạn văn, bảng, hình, công thức `$...$`.
- `[VÍ DỤ]`: đề bài hiện sẵn, phần sau dòng `Lời giải:` bấm mới mở.
- `[CHƯƠNG]`: tài liệu dài thì đặt một mục này trước mỗi chương, web gom các bài phía sau thành một chặng trong lộ trình. Xem `du-lieu/toan-12/cam-nang.txt`.

Tài liệu gửi dần từng chương thì mỗi chương để một file. Trong `mon.txt` ghi một dòng, đúng thứ tự muốn hiện:

```
File kiến thức: mo-dau.txt, chuong-1.txt, chuong-2.txt, chuong-3.txt
```

- File chưa có thì web bỏ qua, tải file đó lên là chương tự hiện, không phải sửa chương cũ. Xem `du-lieu/hoa-hoc-12`.
- `Nhãn:` của các bài không được trùng nhau giữa các file, vì tiến độ học lưu theo nhãn. Nên ghi số bài vào nhãn, ví dụ `4.1`, `4.2`.
- Đã có người học rồi thì đừng đổi nhãn cũ, đổi là mất dấu đã học của bài đó.

### Học lại từ gốc

Lộ trình riêng nằm cạnh phần kiến thức, mỗi chương một file, theo mẫu `mau/nen-mau.txt`. Dán thử ở trang **Nạp thêm nội dung**, chọn **Học từ gốc**.

- Trong `mon.txt`, dòng `Phần nền:` là tên hiện trên web, dòng `File phần nền:` ghi các file được hiện, ví dụ `File phần nền: nen-1.txt, nen-4.txt`. Chưa có dòng này thì phần học từ gốc không hiện.
- Các chương gửi lẫn thứ tự cũng được, web tự xếp theo số chương, số bài.
- Đáp án là số, biểu thức, khoảng, tọa độ, Đúng/Sai hoặc một chữ cái A, B, C, D thì web tự chấm. Đáp án dạng khác thì người học tự so với lời giải.

### Lịch thi

File `du-lieu/lich-thi.txt`. Khi có thông báo mới thì sửa dòng `Mốc`, ví dụ:

```
Mốc: 11/06/2027 - 12/06/2027 | Thi tốt nghiệp THPT | dự kiến
```

- Phần cuối chỉ nhận **chính thức**, **dự kiến** hoặc **chưa công bố**.
- Chưa có ngày thì ghi `chưa có` ở phần đầu, web sẽ không đếm ngược mốc đó.
- Mỗi kì thi phải có dòng `Nguồn` kèm ngày kiểm tra.

## 5. Cách viết một đề

Xem đủ các kiểu câu trong `mau/de-mau.txt`. Phần chính:

```
Tên đề: Đề ôn tập số 11
Mã đề: 1211
Thời gian: 50

PHẦN I. Câu trắc nghiệm nhiều phương án lựa chọn (4,5 điểm)

Câu 1. [Chương I | Biết] Nội dung câu hỏi
A. ...
*B. dấu * đứng trước đáp án đúng
C. ...
D. ...
Lời giải: ...
Mẹo: ...

PHẦN II. Câu trắc nghiệm đúng sai (4 điểm)

Câu 1. Nội dung chung
a) [Đ] ý đúng
Vì: ...
b) [S] ý sai
c) [Đ] ...
d) [S] ...

PHẦN III. Câu trắc nghiệm trả lời ngắn (1,5 điểm)

Câu 1. Nội dung
Đáp án: 28
Đơn vị: cm
```

- **Số phần, số câu, số điểm** do bạn ghi trong đề. Trang chia đều điểm của phần cho các câu. Phần Đúng/Sai tính theo thang 0,1 · 0,25 · 0,5 · 1.
- **Bài cần ôn:** ghi nhãn bài trong ngoặc vuông đầu câu, ví dụ `[Bài 1.2c | Hiểu]`, thì trang Thống kê chỉ đúng bài đó khi làm sai. `node cong-cu/kiem-tra.js` báo lỗi nếu môn không có bài ấy.
- **Công thức:** viết LaTeX giữa hai dấu `$`, ví dụ `$\frac{a}{b}$`, `$\int_0^1 x\,dx$`, `$\vec{u}$`. Công thức hóa học: `$\ce{H2SO4}$`.
- **Chữ:** `**đậm**`, `//nghiêng//`, `x_{1}`, `10^{-3}`, `<u>gạch chân</u>`.
- **Mã lệnh trong dòng:** đặt giữa hai cặp dấu huyền, ví dụ ``` ``<a href="#top">`` ```. Chữ bên trong hiện nguyên từng kí tự, thẻ HTML không chạy.
- **Đoạn mã nhiều dòng:** đặt giữa một dòng ```` ```python ```` (hoặc `html`, `css`, `sql`, `cpp`) và một dòng ```` ``` ````. Dùng được trong đề, lời giải và giáo trình.
- **Bảng:** mỗi hàng một dòng, các ô cách nhau bằng dấu `|`.
- **Bài đọc dùng chung:** viết `Ngữ liệu:` trước câu đầu tiên.
- **Ghi chú** không hiện lên web: bắt đầu dòng bằng `#`.

Có đề Word hay PDF nhiều công thức thì bấm **Chép câu lệnh nhờ Claude chuyển đề** ở trang nạp đề, rồi gửi câu lệnh đó cùng file đề cho Claude.

## 6. Các nút giúp học

- **Sao lưu tiến độ** ở cuối trang tải một tệp `.json` về máy. Tệp có bài đã học, bài làm, sổ câu sai, việc trong lịch thi, lịch ôn, kế hoạch, đồng hồ, ngày học, thẻ, câu hỏi nhanh, ghi chú, điểm, mốc và cả đường dẫn em lưu. Cất tệp ở nơi riêng tư. Tiến độ chỉ nằm trong trình duyệt của máy đang dùng, nên từ ngày học thứ hai, rồi cứ 7 ngày có học thêm, đầu trang chủ hiện dòng nhắc. Bấm **Sao lưu ngay** hoặc **Để mai**.
- **Khôi phục** cho phép chọn cả tệp cũ. Chọn **Gộp** để kết hợp với tiến độ hiện có. Dùng **Thay hẳn** khi muốn lấy dữ liệu trong tệp thay cho dữ liệu trên máy. Trước khi thay, hãy tải một bản sao của tiến độ hiện tại. Web không tự gửi dữ liệu giữa các máy.
- **Che công thức** (đầu mỗi bài có công thức, phím `H`): công thức phần lý thuyết bị làm mờ để tự nhớ lại, bấm từng ô để so. Ví dụ, bài tập và gợi ý không bị che.
- **Gạch bỏ phương án** khi làm đề: bấm dấu ✕ ở cuối phương án, hoặc bấm chuột phải.
- **Luyện lại câu sai**: sổ gom cả câu trong đề lẫn câu hỏi nhanh cuối bài. Mở **Sổ Tay Câu Sai**, bấm **Luyện lại**. Làm đúng thì câu đó tự rời khỏi sổ tay, bỏ dấu tích nếu muốn giữ.

## 7. Khi có gì đó chưa đúng

- **Tải lên rồi mà chưa thấy đề:** chờ đủ 10 phút rồi tải lại trang. Kiểm tra tên file viết thường, đúng dạng `de-11.txt`, nằm trong thư mục `de` của môn.
- **Số đề hiện dấu !** ở bảng chọn đề: bấm vào để xem dòng nào cần sửa. Các đề khác vẫn làm bình thường.
- **Thiếu hình:** trang ghi tên hình bị thiếu. Kiểm tra tên trong đề và tên file có giống hệt nhau không, kể cả chữ hoa.
- **Kéo thư mục mà GitHub không nhận:** dùng Chrome hoặc Edge trên máy tính, hoặc tải từng nhóm file. Mỗi lần tải tối đa 100 file, mỗi file tối đa 25 MB.

## 8. Học mỗi ngày

**Bàn học.** Trong **Việc của em**, chọn **Hôm nay** hoặc **Ngày mai**, gõ tên việc rồi bấm **Thêm**. Việc chưa xong từ hôm trước vẫn nằm ở Hôm nay. Chọn ngôi sao để ghim việc vào **Ưu tiên**. Tích vào ô vuông để hoàn thành, bỏ tích trong **Đã xong** để làm lại. Dấu × xóa việc sau khi xác nhận. Danh sách lưu riêng trên trình duyệt và có trong tệp sao lưu. Đồng hồ tròn và đồng hồ đầu trang điều khiển cùng một phiên, kể cả lúc em chuyển bài.

**Hôm nay học gì?** Ở đầu trang chủ, chọn thẳng bài mới, bài đến hạn hoặc nhóm câu sai. Lần đầu, em có thể bắt đầu với Toán nền. Lần sau, trang ưu tiên lộ trình em đang học dở. Mỗi lượt ôn lấy tối đa 5 câu sai gần nhất của các môn. Trả lời đúng thì câu rời khỏi sổ tay của môn đó. Muốn giữ câu đúng, em hãy luyện trong Sổ Tay Câu Sai và bỏ chọn tự gỡ.

**Nhắc ôn lại.** Bấm **Đánh dấu đã học** ở cuối bài. Trở lại sau 2 ngày và chọn bài ở dòng **Đến lúc ôn**. Bấm **Còn nhớ** để chuyển sang mốc ngày thứ 7, rồi 21 tính từ ngày học. Nếu ôn muộn, các mốc sau cũng dời theo. **Quên rồi** bắt đầu lại từ 2 ngày nữa. Trang dùng ngày trên máy. Bỏ dấu đã học sẽ bỏ lịch ôn của bài đó.

**Kế hoạch của em.** Chọn môn, 30, 60 hoặc 90 phút mỗi ngày và một ngày thi trong lịch. Tích các ngày nghỉ, xem trước rồi bấm **Lưu kế hoạch**. Bấm vào ngày để mở từng bài. Toán nền được xếp trước Toán 12. Trang tính lại theo số bài chưa học và số ngày không nghỉ trước kì thi. Khi chưa có ngày thi sắp tới, em xem kế hoạch 7 ngày. Nếu hết tuần đều là ngày nghỉ, hãy bỏ bớt một dấu tích để có buổi học.

**Đồng hồ học.** Bấm đồng hồ ở đầu trang, chọn **Bắt đầu**. Sau 25 phút học, đồng hồ tự tính 5 phút nghỉ rồi đợi em bắt đầu lượt mới. **Tạm dừng** giữ thời gian để **Tiếp tục**. **Đặt lại** đưa về 25 phút. Em có thể đổi bài và tải lại trang. Một ngày có đánh dấu học, ôn, chấm câu, chấm đề hoặc hoàn tất lượt học chỉ được tính một lần. Tuần bắt đầu vào thứ Hai.

## 9. Học cùng video

Ở đầu một bài, bấm **Thêm video**, đặt tên, dán đường dẫn HTTPS từ YouTube hoặc Google Drive và **Lưu video**. Bấm tên để mở trình phát, **Đóng** để dừng. Chỉ người có quyền xem và video cho phép nhúng mới phát được. Với Drive, dùng liên kết chia sẻ của tệp video. Link nằm trên trình duyệt và trong file sao lưu riêng của em. Đừng đăng file đó lên mạng.

**Vừa xem vừa học.** Trên máy tính, kéo tên video để di chuyển, bấm **Cỡ** để đổi giữa ba kích thước hoặc chọn **Chia đôi**. Bấm **Khung nổi** để trở lại. Trên điện thoại, video nằm ngay dưới thanh đầu trang. **Thu gọn** chừa chỗ đọc và **Mở rộng** hiện lại video. Bấm bài khác trong lộ trình sẽ giữ nguyên trình phát. Tải lại cả trang hoặc đóng video sẽ dừng phát.

**Học theo đoạn.** Mở **Học theo đoạn** dưới tên video. Với YouTube, chọn **Tốc độ YouTube** để xem ở 1×, 1,25× hoặc 1,5×. Điền phút bắt đầu và kết thúc (ví dụ 1:30 và 3:45), bấm **Lưu đoạn**, rồi mở video. Để trống kết thúc nếu muốn xem đến hết. Điền mốc thời gian và ghi chú riêng rồi bấm **Thêm ghi chú**. Với YouTube, bấm mốc để tua và chọn tốc độ 1×, 1,25× hoặc 1,5×. Lưu lại đoạn đang mở sẽ tải lại khung. Với Drive, em dùng các mốc để tự kéo thanh thời gian trong trình phát.

**Lớp học online.** Từ trang chủ hoặc đầu bài, mở **Lớp học online**. Thêm tên và địa chỉ HTTPS của trang, dùng **Lên**, **Xuống**, **Sửa** hoặc **Xóa** để quản lí. Ngay trong bài đang học, chọn lớp rồi bấm **Mở cạnh bài học**. Trình duyệt có thể yêu cầu cho phép cửa sổ bật lên hoặc mở tab mới. Em đăng nhập trực tiếp trên trang của lớp. ALLIN10 không nhúng trang đăng nhập và không nhận mật khẩu.

**Kiểm tra đường dẫn.** Dùng địa chỉ bắt đầu bằng `https://`. Trang không nhận địa chỉ chứa tên đăng nhập hoặc mật khẩu trước dấu @. Nếu thấy cảnh báo về `pwd=`, `token=` hoặc `password=`, nên bấm **Hủy**, xin đường dẫn thông thường rồi lưu lại. Cảnh báo cũng áp dụng khi khôi phục. Tên, ghi chú và link chỉ lưu trên trình duyệt và trong bản sao lưu của em. Không chia sẻ bản sao lưu cho người khác.

## 10. Ôn kiến thức

**Câu hỏi nhanh.** Cuối bài có câu hỏi, bấm một đáp án để xem kết quả kèm lời giải. Câu sai tự vào sổ câu sai của môn và vào mục **Sổ câu sai** ở trang chủ. Bấm **Làm lại câu hỏi nhanh** để tự thử lần nữa. Làm lại đúng ngay trong bài chưa gỡ câu khỏi sổ, vì vừa xem lời giải xong thì chưa chắc đã nhớ. Ôn lại đúng trong sổ mới gỡ. Nếu bài chưa có câu hỏi, trang không hiện khung này.

Người soạn xem [mẫu cẩm nang](mau/cam-nang-mau.txt). Đặt một dòng `[CÂU HỎI NHANH]` sau bài và ví dụ, trước bài tiếp theo. Viết từ 3 đến 5 câu, đánh số liên tiếp từ `Câu 1.`. Mỗi câu có bốn lựa chọn A, B, C, D khác nhau, đánh dấu * ngay trước chữ cái đúng và kết thúc bằng dòng `Lời giải:` kèm giải thích. Chọn **Nạp thêm nội dung → Kiến thức** để kiểm tra và bấm thử. Bấm trong bản xem trước không ghi tiến độ.

**Thẻ ghi nhớ.** Bấm **Thẻ ghi nhớ** ở đầu bài có phần Cần nhớ hoặc công thức. Tự nhẩm đáp án rồi chạm vào thẻ để lật. Chọn **Đã thuộc** hoặc **Chưa thuộc** để chuyển sang thẻ tiếp theo. Bấm tên nhóm để chỉ xem lại những thẻ trong nhóm đó, hoặc **Tất cả** để học cả thẻ chưa phân loại.

**Tìm bài học.** Chọn kính lúp ở đầu trang, gõ một phần tiêu đề hoặc nội dung. Ví dụ, `dao ham` và `đạo hàm` cho cùng kết quả. Chọn môn nếu cần thu hẹp, bấm kết quả để đến thẳng bài. Nút quay lại của trình duyệt đưa em về danh sách vừa tìm.

**Ghi chú và tô đậm.** Mở **Ghi chú** trong bài, gõ lời nhắc rồi lưu. Để đánh dấu một đoạn chữ, kéo chuột hoặc nhấn giữ và chọn đoạn trong phần đọc, bấm **Tô đậm** hoặc **Ghi chú đoạn này**. Chọn đoạn ngắn, tối đa 2.000 kí tự, tránh kéo qua công thức hay nút bấm. Bấm vùng đã tô để sửa. Trang chủ → **Ghi chú** gom tất cả theo môn. Bấm tên bài để trở lại. Nếu bài được biên tập và đoạn cũ không còn, lời nhắc vẫn có trong danh sách.

**Bảng công thức.** Trong lộ trình hoặc đầu bài, chọn **Bảng công thức**. Đổi môn ở ô **Môn**, tìm bằng tên chủ đề hoặc kí hiệu. Ví dụ, ở Toán hãy gõ `dao ham`. Bấm tiêu đề để đọc lại ngữ cảnh, điều kiện áp dụng và ví dụ. Bảng lấy từ bài đang có, gồm cả biểu thức minh họa. Tin học có mẫu cú pháp, Ngữ văn có khung trả lời. **In bảng** chỉ in phần đang lọc. Xóa từ tìm nếu muốn in tất cả.

## 11. Theo dõi tiến bộ

**Thống kê.** Chọn **Thống kê** trên trang chủ, chọn một môn để xem theo chương và dạng bài. Bấm vào một trong ba bài có tỉ lệ sai cao nhất để đọc lại. Nếu bằng nhau, bài sai nhiều câu hơn được ưu tiên. Kết quả luyện lại thay cho kết quả trước của câu đó. Bài nền và câu hỏi nhanh tính theo lần kiểm tra còn lưu. Liên kết ôn tập lấy theo bài ghi sẵn trong câu, ví dụ `[Bài 1.2c | Hiểu]`. Câu không ghi bài thì được gợi ý theo nhãn chương và từ khóa.

**Sổ điểm thi thử.** Trên trang chủ chọn **Sổ điểm thi thử**, chọn môn, ngày thi rồi nhập điểm theo thang 10 và bấm **Lưu điểm**. Mỗi môn lưu một điểm mỗi ngày. Dùng **Sửa** để thay điểm ngày đó, **Xóa** để bỏ. Muốn so sánh, nhập mốc của riêng em và bấm **Lưu mốc**. Đường nét đứt biểu thị mốc, các chấm biểu thị từng ngày thi. Dùng **Bỏ mốc** khi không cần nữa. Chỉ nhập điểm của em trên thiết bị riêng và giữ kín tệp sao lưu.

**Báo cáo tuần.** Chọn **Báo cáo tuần** trên trang chủ, rồi **In báo cáo** nếu muốn giữ một bản giấy. Số ngày và bài đánh dấu đã học tính từ thứ Hai đến hôm nay theo giờ trên máy. Báo cáo ghi tổng số theo môn và tối đa bốn bài mới xong để gọn trên một trang. Phần còn yếu dùng cả kết quả chưa khắc phục từ trước. Báo cáo được tạo trên thiết bị của em.

## 12. Học khi mất mạng

**Cài và học ngoại tuyến.** Khi có mạng, chọn **Học ngoại tuyến** trên trang chủ. Trên Android, dùng **Cài ứng dụng** nếu có hoặc chọn **Thêm vào màn hình chính** trong trình đơn Chrome. Trên iPhone, sao lưu tiến độ trong Safari trước, vì ứng dụng vừa cài bắt đầu trống, rồi vào Safari → Chia sẻ → Thêm vào MH chính. Cài xong thì mở ứng dụng, bấm **Khôi phục** và chọn tệp vừa tải. Mở bằng biểu tượng mới, chọn **Tải để học ngoại tuyến** và đợi thông báo đã tải xong. Thử tắt mạng và mở một bài. Khi có mạng, mở lại web để nhận bản mới. Tải lại các bài trước khi đi học nếu có thêm nội dung. Video và lớp học bên ngoài cần kết nối. Nếu xóa dữ liệu trang hoặc máy tự dọn bộ nhớ, cần tải lại. Nhớ sao lưu tiến độ thường xuyên.
