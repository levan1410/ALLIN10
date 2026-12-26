# Mục tiêu nội dung: soạn hết bài học còn thiếu của ALLIN10

Kho: https://github.com/levan1410/ALLIN10

## 1. Kết quả cần đạt
Soạn đủ 30 lượt ở mục 5, mỗi lượt là một file trong `ban-soan/`. Chỉ xong khi mọi ô đã tích và có bằng chứng kiểm tra ở mục 4. Người dùng không ngồi trực: KHÔNG dừng để hỏi, KHÔNG chờ nhắn "tiếp", soạn liền tới hết.

## 2. Quy tắc
- Tạo nhánh `codex-noi-dung` từ `main` mới nhất. Không đẩy lên `main`, không tự gộp, không sửa `engine/` hay `du-lieu/`
- **Chuẩn chất lượng:** đọc kĩ Bài 1.1 và 1.2 trong `du-lieu/toan-12/nen-1.txt` trước. Bài mới phải giảng đầy đủ ngang hai bài đó. Bản nháp Toán nền cũ của nhánh `codex-nang-cap` KHÔNG đạt: lý thuyết vài câu, 10 bài tập cùng một kiểu chỉ đổi số. Không dùng lại
- **Không sinh bài bằng script, vòng lặp hay khuôn thay số.** Từng bài phải được viết riêng. Script chỉ dùng để KIỂM đáp án
- Kho công khai: không ghi thông tin cá nhân của ai
- Tên riêng, năm, số liệu, tác phẩm phải tra nguồn. Không tra được thì bỏ ra và ghi vào `ban-soan/TIEN-DO-NOI-DUNG.md`, không đoán

## 3. Cách làm
1. Làm đúng thứ tự mục 5. Mỗi lượt: soạn, tự học lại như người mất gốc, sửa chỗ khó hiểu, kiểm đáp án, commit riêng, đẩy nhánh lên, cập nhật tiến độ
2. Sau lượt đầu tiên, so từng mục với Bài 1.1. Còn mỏng hơn thì viết lại rồi mới làm tiếp
3. Chương Toán II tới VI: tự lập danh sách bài nhỏ rồi soạn HẾT cả chương trong lượt đó
4. Bị ngắt thì đọc file tiến độ và làm tiếp từ ô chưa tích đầu tiên
5. Gần hết hạn mức thì dừng ở cuối một bài trọn vẹn. Thà ít bài mà kĩ, không viết sơ sài cho đủ số

## 4. Điều kiện hoàn thành
- [ ] Mỗi bài có đủ mọi mục trong cấu trúc của môn đó
- [ ] Mọi đáp án số đã tính lại bằng cách độc lập với lời giải, lưu ở `ban-soan/kiem-chung/`. Câu không tính bằng mã được thì đọc lại lần hai và ghi rõ
- [ ] Mỗi câu trắc nghiệm có đúng một đáp án đúng. Vị trí đáp án đúng chia đều A, B, C, D
- [ ] Toán nền: mỗi bài ít nhất 1.500 chữ và 10 câu luyện tập có từ 3 kiểu hỏi trở lên. Ghi số chữ từng bài vào file tiến độ
- [ ] Mở một pull request vào `main`, liệt kê bài đã xong, bài chưa xong, chỗ chưa kiểm được. KHÔNG tự gộp

## 5. Danh sách 30 lượt

### Toán nền

CẤU TRÚC BẮT BUỘC (viết đúng tiêu đề này)
    ## Tên chương hoặc tên phần
    ### Bài x.y. Tên bài
**Cần nhớ**: kiến thức cũ cần dùng, kiến thức mới, cách đọc từng kí hiệu mới, bảng tóm tắt nếu có ích. Viết ĐỦ công thức của bài
**Vì sao**: giải thích bản chất bằng hình ảnh đời thường, không bắt học vẹt
**Ví dụ mẫu**: 3 ví dụ (rất dễ, dễ, vừa). Mỗi bước ghi rõ làm gì và vì sao
**Tự làm lại**: 1 bài giống ví dụ 3, cho sẵn khung có chỗ trống, sau đó dòng "Lời giải:" và lời giải đủ bước
**Luyện tập**: 10 câu gồm 4 câu [Rất dễ], 4 câu [Dễ], 2 câu [Vừa], theo mẫu:
Câu 1. [Rất dễ] Đề bài
Gợi ý 1: nên bắt đầu từ đâu
Gợi ý 2: bước tiếp theo
Đáp án: $...$
Lời giải: từng bước
Nếu sai: thường nhầm chỗ nào, xem lại mục nào
**Từ khóa tìm video**: 2 cụm từ

YÊU CẦU RIÊNG
- 10 câu luyện tập phải có ít nhất 3 kiểu hỏi khác nhau, không chỉ đổi số
- Độ dài mỗi bài khoảng 1.500 đến 2.500 chữ. Dạy đủ ý của tên bài, không thu hẹp còn một mẹo
- Công thức viết LaTeX trong dấu $...$, dấu nhân dùng \cdot
- Nếu cần hình vẽ thì mô tả bằng chữ và lập bảng giá trị, không ghi "xem hình"

- [ ] **Chương I, bài 1.3 đến 1.6** → `ban-soan/toan-nen/luot-01.md`
  Bài 1.1 (cộng trừ số âm, bỏ ngoặc) và Bài 1.2 (nhân chia số âm, lũy thừa, thứ tự phép tính) đã có. Lượt này soạn, giữ đúng số bài: Bài 1.3. Phân số từ đầu: rút gọn, quy đồng, cộng trừ nhân chia phân số; Bài 1.4. Biến đổi biểu thức có chữ: nhân đa thức, ba hằng đẳng thức quen gặp và rút gọn; Bài 1.5. Giải phương trình bậc nhất một ẩn và quy tắc chuyển vế đổi dấu; Bài 1.6. Giải phương trình bậc hai một ẩn (trường hợp khuyết và công thức nghiệm Δ)

- [ ] **Chương I, bài 1.7 đến 1.10** → `ban-soan/toan-nen/luot-02.md`
  Bài 1.1 (cộng trừ số âm, bỏ ngoặc) và Bài 1.2 (nhân chia số âm, lũy thừa, thứ tự phép tính) đã có. Lượt này soạn, giữ đúng số bài: Bài 1.7. Tập xác định cơ bản (mẫu khác 0, căn thức) và cách đọc kí hiệu khoảng, đoạn, vô cực; Bài 1.8. Xét dấu biểu thức bậc nhất, bậc hai và lập bảng xét dấu; Bài 1.9. Hệ trục tọa độ Oxy và cách đọc thông tin từ một đồ thị hàm số; Bài 1.10. Giới hạn cơ bản tại vô cực và tại một điểm

- [ ] **Chương I, bài 1.11 đến 1.14** → `ban-soan/toan-nen/luot-03.md`
  Bài 1.1 (cộng trừ số âm, bỏ ngoặc) và Bài 1.2 (nhân chia số âm, lũy thừa, thứ tự phép tính) đã có. Lượt này soạn, giữ đúng số bài: Bài 1.11. Đạo hàm là gì và bảng công thức đạo hàm của hàm đa thức cơ bản; Bài 1.12. Quy tắc tính đạo hàm của tích, thương, hàm phân thức và hàm hợp đơn giản; Bài 1.13. Khái niệm đồng biến, nghịch biến; đọc khoảng đơn điệu từ đồ thị và bảng biến thiên; Bài 1.14. Tìm khoảng đồng biến, nghịch biến của hàm đa thức bằng bảng biến thiên

- [ ] **Chương I, bài 1.15 đến 1.18** → `ban-soan/toan-nen/luot-04.md`
  Bài 1.1 (cộng trừ số âm, bỏ ngoặc) và Bài 1.2 (nhân chia số âm, lũy thừa, thứ tự phép tính) đã có. Lượt này soạn, giữ đúng số bài: Bài 1.15. Tìm khoảng đồng biến, nghịch biến của hàm phân thức hữu tỉ; Bài 1.16. Khái niệm cực đại, cực tiểu; phân biệt điểm cực trị và giá trị cực trị; Bài 1.17. Quy trình tìm cực trị của hàm đa thức và hàm phân thức bằng dấu đạo hàm cấp một; Bài 1.18. Khái niệm GTLN, GTNN; phân biệt với cực trị và cách đọc từ đồ thị, bảng biến thiên

- [ ] **Chương I, bài 1.19 đến 1.22** → `ban-soan/toan-nen/luot-05.md`
  Bài 1.1 (cộng trừ số âm, bỏ ngoặc) và Bài 1.2 (nhân chia số âm, lũy thừa, thứ tự phép tính) đã có. Lượt này soạn, giữ đúng số bài: Bài 1.19. Quy tắc 3 bước tìm GTLN, GTNN của hàm số liên tục trên một đoạn [a; b]; Bài 1.20. Tìm GTLN, GTNN trên một khoảng hoặc nửa khoảng bằng bảng biến thiên; Bài 1.21. Đường tiệm cận ngang: hình dung, đọc từ bảng biến thiên và cách tìm; Bài 1.22. Đường tiệm cận đứng: hình dung, đọc từ bảng biến thiên và cách tìm

- [ ] **Chương I, bài 1.23 đến 1.26** → `ban-soan/toan-nen/luot-06.md`
  Bài 1.1 (cộng trừ số âm, bỏ ngoặc) và Bài 1.2 (nhân chia số âm, lũy thừa, thứ tự phép tính) đã có. Lượt này soạn, giữ đúng số bài: Bài 1.23. Đường tiệm cận xiên: tìm bằng phép chia đa thức và giới hạn; Bài 1.24. Sơ đồ khảo sát hàm số; khảo sát và vẽ đồ thị hàm bậc ba (kèm tâm đối xứng); Bài 1.25. Khảo sát và vẽ đồ thị hàm phân thức bậc nhất trên bậc nhất; Bài 1.26. Khảo sát và vẽ đồ thị hàm phân thức bậc hai trên bậc nhất

- [ ] **Chương I, bài 1.27 đến 1.30** → `ban-soan/toan-nen/luot-07.md`
  Bài 1.1 (cộng trừ số âm, bỏ ngoặc) và Bài 1.2 (nhân chia số âm, lũy thừa, thứ tự phép tính) đã có. Lượt này soạn, giữ đúng số bài: Bài 1.27. Nhận dạng đồ thị và đọc dấu các hệ số từ hình vẽ; Bài 1.28. Tốc độ thay đổi tức thời của một đại lượng (chuyển động, sinh học, kinh tế); Bài 1.29. Quy trình 3 bước giải bài toán tối ưu hóa hình học (diện tích, thể tích, chi phí); Bài 1.30. Giải bài toán tối ưu hóa kinh tế đơn giản (hàm cầu, doanh thu, lợi nhuận)

- [ ] **Chương I, bài 1.31 và 1.32** → `ban-soan/toan-nen/luot-08.md`
  Bài 1.1 (cộng trừ số âm, bỏ ngoặc) và Bài 1.2 (nhân chia số âm, lũy thừa, thứ tự phép tính) đã có. Lượt này soạn, giữ đúng số bài: Bài 1.31. Luyện dạng trắc nghiệm nhiều lựa chọn và trắc nghiệm đúng/sai Chương I; Bài 1.32. Luyện dạng trả lời ngắn và bài toán thực tế tổng hợp Chương I

- [ ] **Chương II** → `ban-soan/toan-nen/luot-09.md`
  Trước hết lập danh sách các bài học nhỏ của chương, đánh số từ Bài 2.1, mỗi bài đúng một ý. Mở đầu bằng 3 đến 5 bài lấy lại gốc: tọa độ trên mặt phẳng, vectơ trong mặt phẳng, định lí Pythagore, căn bậc hai, hình hộp và hình chóp. Sau đó phủ đủ các ý: vectơ trong không gian và các phép toán, quy tắc hình hộp, tích vô hướng, hệ trục Oxyz, tọa độ điểm và vectơ, biểu thức tọa độ của các phép toán, khoảng cách, góc, bài toán thực tế. Cuối chương có 2 bài ôn tập theo dạng trắc nghiệm, đúng sai, trả lời ngắn. Soạn hết cả chương.

- [ ] **Chương III** → `ban-soan/toan-nen/luot-10.md`
  Trước hết lập danh sách các bài học nhỏ của chương, đánh số từ Bài 3.1, mỗi bài đúng một ý. Mở đầu bằng 3 đến 5 bài lấy lại gốc: số trung bình, trung vị, tứ phân vị, đọc bảng tần số ghép nhóm. Sau đó phủ đủ các ý: khoảng biến thiên, khoảng tứ phân vị, phương sai, độ lệch chuẩn, so sánh độ phân tán của hai mẫu, giá trị ngoại lệ. Cuối chương có 2 bài ôn tập theo dạng trắc nghiệm, đúng sai, trả lời ngắn. Soạn hết cả chương.

- [ ] **Chương IV** → `ban-soan/toan-nen/luot-11.md`
  Trước hết lập danh sách các bài học nhỏ của chương, đánh số từ Bài 4.1, mỗi bài đúng một ý. Mở đầu bằng 3 đến 5 bài lấy lại gốc: bảng đạo hàm, lũy thừa số mũ âm và phân số, hàm mũ, lôgarit, lượng giác cơ bản, diện tích hình quen thuộc. Sau đó phủ đủ các ý: khái niệm nguyên hàm, tính chất, bảng nguyên hàm, tích phân, công thức Newton – Leibniz, tính chất tích phân, diện tích hình phẳng, thể tích vật thể và khối tròn xoay, bài toán quãng đường và vận tốc. Cuối chương có 2 bài ôn tập theo dạng trắc nghiệm, đúng sai, trả lời ngắn. Soạn hết cả chương.

- [ ] **Chương V** → `ban-soan/toan-nen/luot-12.md`
  Trước hết lập danh sách các bài học nhỏ của chương, đánh số từ Bài 5.1, mỗi bài đúng một ý. Mở đầu bằng 3 đến 5 bài lấy lại gốc: tọa độ điểm và vectơ trong không gian, tích vô hướng, giải hệ phương trình, đường thẳng trong mặt phẳng. Sau đó phủ đủ các ý: tích có hướng, phương trình mặt phẳng, phương trình đường thẳng, góc và khoảng cách, vị trí tương đối, phương trình mặt cầu, bài toán thực tế. Cuối chương có 2 bài ôn tập theo dạng trắc nghiệm, đúng sai, trả lời ngắn. Soạn hết cả chương.

- [ ] **Chương VI** → `ban-soan/toan-nen/luot-13.md`
  Trước hết lập danh sách các bài học nhỏ của chương, đánh số từ Bài 6.1, mỗi bài đúng một ý. Mở đầu bằng 3 đến 5 bài lấy lại gốc: phép đếm, tổ hợp, biến cố, xác suất cổ điển, quy tắc cộng và nhân xác suất. Sau đó phủ đủ các ý: khái niệm xác suất có điều kiện, bảng hai chiều, sơ đồ cây, công thức nhân, công thức xác suất toàn phần, công thức Bayes, bài toán xét nghiệm và kiểm tra sản phẩm. Cuối chương có 2 bài ôn tập theo dạng trắc nghiệm, đúng sai, trả lời ngắn. Soạn hết cả chương.

### Ngữ văn 12

CẤU TRÚC (viết đúng cấp tiêu đề)
    ## Tên chương hoặc tên phần
    ### Bài n. Tên bài
    #### Cần nhớ (tối đa 6 gạch đầu dòng)
    #### Kiến thức gốc
    #### Cách làm từng bước
    #### Ví dụ mẫu có phân tích vì sao đúng, vì sao sai
    #### Các bẫy thường gặp
    #### Câu hỏi luyện tập (10 câu trắc nghiệm 4 lựa chọn, tăng dần độ khó)
    #### Đáp án và giải thích (nói rõ vì sao từng phương án còn lại sai)

YÊU CẦU RIÊNG
- Phục vụ cả thi tốt nghiệp THPT (tự luận 120 phút) và phần Văn học, Ngôn ngữ của bài thi QDA (50 câu trắc nghiệm trong 55 phút)
- Tác phẩm còn bản quyền chỉ trích dưới 2 câu và ghi tên tác giả, còn lại ghi "mở sách giáo khoa, đọc đoạn từ... đến..."
- Tên tác phẩm, năm sáng tác, chi tiết nhân vật phải đối chiếu nguồn. Kiểm tra mục lục sách Ngữ văn 12 hiện hành trước khi viết

- [ ] **Phần 2, tác giả và tác phẩm trong sách** → `ban-soan/ngu-van-12/luot-01.md`
  Mỗi văn bản đọc chính trong sách là một bài: tác giả, hoàn cảnh ra đời, tóm tắt bằng lời của em, nội dung, nghệ thuật, ý nghĩa, 3 dẫn chứng dễ nhớ, và cách đem tác phẩm vào bài viết so sánh. Chưa viết phần Hồ Chí Minh ở lượt này.

- [ ] **Phần 2B, chuyên đề Hồ Chí Minh** → `ban-soan/ngu-van-12/luot-02.md`
  Soạn 4 bài: cuộc đời và quan điểm sáng tác; phong cách nghệ thuật qua văn chính luận, truyện kí và thơ; các văn bản có trong sách Ngữ văn 12; cách vận dụng vào bài viết và câu trắc nghiệm.

- [ ] **Phần 3, tiếng Việt** → `ban-soan/ngu-van-12/luot-03.md`
  Soạn 8 bài: chính tả và dùng từ đúng nghĩa; từ dễ nhầm và từ Hán Việt; lỗi ngữ pháp trong câu; lỗi lô gích và mơ hồ; biện pháp tu từ; phép liên kết và mạch lạc; phong cách ngôn ngữ, ngôn ngữ trang trọng và thân mật; nghĩa của từ trong ngữ cảnh. Chú trọng dạng tìm lỗi sai, điền từ, chọn từ khác nhóm.

- [ ] **Phần 4, viết nghị luận** → `ban-soan/ngu-van-12/luot-04.md`
  Soạn 6 bài: đoạn văn nghị luận xã hội khoảng 200 chữ; đoạn văn nghị luận văn học khoảng 200 chữ; bài nghị luận xã hội khoảng 600 chữ; bài so sánh, đánh giá hai tác phẩm; cách tìm ý và dẫn chứng khi bí; cách chia thời gian 120 phút. Ở phần này, thay 10 câu trắc nghiệm bằng 3 đề luyện viết, mỗi đề có dàn ý, bài mẫu tự viết và bảng tự chấm điểm.

- [ ] **Phần 5, bổ trợ lớp 10 và 11** → `ban-soan/ngu-van-12/luot-05.md`
  Soạn 6 bài: thần thoại, sử thi, truyện dân gian; thơ trung đại và thơ Mới; truyện hiện đại lớp 10, 11; kịch và nghị luận lớp 10, 11; các giai đoạn văn học Việt Nam cần nhớ; cách làm nhanh câu trắc nghiệm đọc hiểu theo chùm.

### V-ACT

CẤU TRÚC (viết đúng cấp tiêu đề)
    ## Tên chương hoặc tên phần
    ### Bài n. Tên bài
    #### Cần nhớ (tối đa 6 gạch đầu dòng)
    #### Kiến thức gốc
    #### Cách làm từng bước
    #### Ví dụ phân tích (3 ví dụ tự soạn, từ dễ đến khó)
    #### Các bẫy thường gặp
    #### Bài tập tự kiểm tra (10 câu trắc nghiệm 4 lựa chọn, đúng một đáp án đúng)
    #### Đáp án và lời giải chi tiết (nói rõ vì sao từng phương án còn lại sai)

- [ ] **Tiếng Anh, bài 19 đến 21** → `ban-soan/v-act/luot-01.md`
  Bài 1 đến 18 đã có. Lượt này soạn: Bài 19. Cụm động từ 2 và 3 thành phần; Bài 20. Cách làm dạng tìm lỗi sai; Bài 21. Cách làm dạng viết lại câu đồng nghĩa.
  - Giải thích bằng tiếng Việt, câu tiếng Anh nào cũng có bản dịch
  - Phần được hỏi trong câu tìm lỗi sai đặt trong <u>...</u> và ghi (A), (B), (C), (D)
  - Bài 19 có bảng ít nhất 80 cụm động từ chia theo chủ đề: cụm từ, nghĩa, câu ví dụ, bản dịch

- [ ] **Tiếng Anh, bài 22 và 23** → `ban-soan/v-act/luot-02.md`
  Bài 1 đến 21 đã có. Lượt này soạn: Bài 22. Cách đọc đoạn văn nhanh và làm bài đọc hiểu; Bài 23. Sắp xếp hội thoại, đoạn văn và đọc điền khuyết thông tin.
  - Giải thích bằng tiếng Việt, đoạn văn nào cũng có bản dịch để sau phần đáp án
  - Mỗi bài có 4 đoạn văn tự viết, dài dần từ 120 tới 300 từ
  - Chỉ rõ câu nào trong đoạn cho ra đáp án

- [ ] **Tiếng Việt** → `ban-soan/v-act/luot-03.md`
  Soạn 6 bài bám theo các dạng câu tiếng Việt trong đề minh họa: từ ngữ và chính tả; lỗi câu; biện pháp tu từ và nghĩa của từ; kiến thức văn học hay hỏi; đọc hiểu đoạn thơ; đọc hiểu đoạn văn xuôi và văn bản thông tin.
  - Ngữ liệu còn bản quyền chỉ trích dưới 2 câu, ưu tiên văn bản tự viết và ca dao, thơ trung đại
  - Tên tác giả, tác phẩm phải đối chiếu nguồn

- [ ] **Tư duy khoa học, lô gích và số liệu** → `ban-soan/v-act/luot-04.md`
  Soạn 6 bài: suy luận từ các điều kiện cho sẵn; bài toán sắp xếp vị trí, thứ tự; bài toán ghép nhóm; đọc bảng số liệu; đọc biểu đồ cột, tròn, đường; tính phần trăm, tỉ lệ, mức tăng giảm.
  - Bảng số liệu viết đầy đủ bằng chữ và số, không ghi "xem hình". Biểu đồ thì cho bảng số liệu tương ứng
  - Số liệu tự đặt ra thì ghi "số liệu minh họa"
  - Kiến thức nền cần dùng phải cho sẵn trong đề, như cách ra đề thật
  - Tính lại từng phép tính. Công thức viết trong dấu $...$
  - Mỗi bài lô gích phải chỉ có đúng một cách xếp thỏa mãn từng câu hỏi. Thử hết mọi trường hợp để kiểm tra

- [ ] **Tư duy khoa học, suy luận khoa học** → `ban-soan/v-act/luot-05.md`
  Soạn 6 bài: cách đọc một thí nghiệm (biến độc lập, biến phụ thuộc, đối chứng); chùm câu Vật lí; chùm câu Hóa học; chùm câu Sinh học; chùm câu Địa lí, kinh tế; chùm câu Lịch sử, xã hội. Bỏ lĩnh vực nào không có trong đề minh họa mới nhất và nói rõ. Mỗi chùm có 1 ngữ cảnh và 3 câu hỏi.
  - Bảng số liệu viết đầy đủ bằng chữ và số, không ghi "xem hình". Biểu đồ thì cho bảng số liệu tương ứng
  - Số liệu tự đặt ra thì ghi "số liệu minh họa"
  - Kiến thức nền cần dùng phải cho sẵn trong đề, như cách ra đề thật
  - Tính lại từng phép tính. Công thức viết trong dấu $...$

### Hóa học 12

CẤU TRÚC (viết đúng cấp tiêu đề)
    ## Tên chương hoặc tên phần
    ### Bài n. Tên bài
    #### Cần nhớ (tối đa 6 gạch đầu dòng)
    #### Kiến thức gốc (cấu tạo, tính chất, phản ứng, giải thích vì sao)
    #### Thí nghiệm và ứng dụng
    #### Cách giải từng dạng bài
    #### Ví dụ mẫu (4 ví dụ: 2 rất dễ, 1 vừa, 1 khó, viết đủ từng bước tính)
    #### Các bẫy thường gặp
    #### Câu hỏi tự kiểm tra (10 câu: 5 trắc nghiệm, 2 đúng sai mỗi câu 4 ý, 3 trả lời ngắn)
    #### Đáp án và lời giải chi tiết
    #### Đọc thêm (phần vượt chương trình, để riêng ở đây)

YÊU CẦU RIÊNG
- Công thức hóa học viết \ce{...} trong dấu $...$. Mọi phương trình phải cân bằng và ghi điều kiện
- Tên chất theo danh pháp IUPAC như sách mới
- Bài toán tính lượng: kiểm tra lại bằng bảo toàn khối lượng hoặc bảo toàn electron
- Hiện tượng thí nghiệm và số liệu (nhiệt độ sôi, thế điện cực...) phải đối chiếu nguồn

- [ ] **Chương 2** → `ban-soan/hoa-hoc-12/luot-01.md`
  Lượt này soạn trọn vẹn Chương 2. Carbohydrate, gồm Bài 4 đến Bài 7 theo mục lục sách Kết nối tri thức. Phủ đủ các ý: glucose, fructose, saccharose, maltose, tinh bột, cellulose, phản ứng nhận biết, lên men, thủy phân.

- [ ] **Chương 3** → `ban-soan/hoa-hoc-12/luot-02.md`
  Lượt này soạn trọn vẹn Chương 3. Hợp chất chứa nitrogen, gồm Bài 8 đến Bài 11 theo mục lục sách Kết nối tri thức. Phủ đủ các ý: amine, amino acid, peptide, protein, enzyme, tính lưỡng tính, phản ứng màu biuret, điện di.

- [ ] **Chương 4** → `ban-soan/hoa-hoc-12/luot-03.md`
  Lượt này soạn trọn vẹn Chương 4. Polymer, gồm Bài 12 đến Bài 14 theo mục lục sách Kết nối tri thức. Phủ đủ các ý: khái niệm, trùng hợp, trùng ngưng, chất dẻo, tơ, cao su, keo dán, vật liệu composite, tái chế.

- [ ] **Chương 5** → `ban-soan/hoa-hoc-12/luot-04.md`
  Lượt này soạn trọn vẹn Chương 5. Pin điện và điện phân, gồm Bài 15 đến Bài 17 theo mục lục sách Kết nối tri thức. Phủ đủ các ý: thế điện cực chuẩn, dãy điện hóa, pin Galvani, sức điện động, điện phân nóng chảy và dung dịch, định luật Faraday.

- [ ] **Chương 6** → `ban-soan/hoa-hoc-12/luot-05.md`
  Lượt này soạn trọn vẹn Chương 6. Đại cương về kim loại, gồm Bài 18 đến Bài 23 theo mục lục sách Kết nối tri thức. Phủ đủ các ý: liên kết kim loại, tính chất vật lí và hóa học, tách kim loại, hợp kim, ăn mòn và chống ăn mòn.

- [ ] **Chương 7** → `ban-soan/hoa-hoc-12/luot-06.md`
  Lượt này soạn trọn vẹn Chương 7. Nguyên tố nhóm IA và nhóm IIA, gồm Bài 24 đến Bài 26 theo mục lục sách Kết nối tri thức. Phủ đủ các ý: đơn chất và hợp chất nhóm IA, IIA, nhận biết ion, nước cứng và cách làm mềm, sản xuất soda.

- [ ] **Chương 8** → `ban-soan/hoa-hoc-12/luot-07.md`
  Lượt này soạn trọn vẹn Chương 8. Sơ lược về dãy kim loại chuyển tiếp thứ nhất và phức chất, gồm Bài 27 đến Bài 30 theo mục lục sách Kết nối tri thức. Phủ đủ các ý: đặc điểm kim loại chuyển tiếp, số oxi hóa, chuẩn độ, cấu tạo phức chất, phối tử, tính chất và ứng dụng của phức chất.

## 6. Quy tắc viết cho mọi môn
- Người học lớp 12, đang yếu, tự học một mình. Mỗi đoạn tối đa 4 câu, câu ngắn, từ chuyên môn gặp lần đầu phải giải thích ngay
- Theo Chương trình GDPT 2018, sách Kết nối tri thức với cuộc sống
- Tự viết toàn bộ. Không chép nguyên văn sách, đề thi hay tài liệu có bản quyền
- Không viết "tương tự", "dễ thấy". Không bỏ bước giải
- KHÔNG chèn số trích dẫn, dấu [cite] hay link vào giữa bài. Nguồn chỉ ghi ở mục cuối cùng, tên là "Nguồn đã dùng"
- Số liệu không tìm được nguồn thì bỏ, không đoán
- Chỉ viết nội dung bài học, không viết lời chào, không tóm tắt kế hoạch
- Tự làm lại mọi câu hỏi trước khi gửi, sửa hết đáp án sai
