# HƯỚNG DẪN VIẾT TỔNG QUAN NGHIÊN CỨU, CƠ SỞ LÝ THUYẾT & GIẢ THUYẾT

Áp dụng module này khi viết **Chương Cơ sở lý thuyết và Tổng quan nghiên cứu** (Chương 1 trong bố cục 4 chương hoặc kết hợp Chương 1.1 & Chương 2 trong bố cục 5 chương).

> **Lưu ý điều phối cấu trúc 5 chương (Tránh trùng lặp nội dung):** Nếu đề tài vận hành theo bố cục 5 chương chuẩn NEU và đã bố trí tiểu mục Tổng quan nghiên cứu tại Chương 1 (Mục 1.1), AI BỎ QUA Mục 1 của tài liệu này khi viết Chương 2, bắt đầu viết thẳng từ **Mục 2: Quy trình viết Cơ sở lý thuyết nền tảng** và **Mục 3: Khái niệm cơ bản** để tránh lặp lại nội dung đã viết.

---

## 1. Quy chuẩn viết Tổng quan nghiên cứu (Thematic 2D Synthesis)

### Nguyên tắc tổ chức Ma trận 2 chiều
- **Trục 1 (Theo luồng nội dung / Mối quan hệ cốt lõi):** Chia phần tổng quan thành các tiểu mục ứng với từng hướng nghiên cứu chính đã khai báo trong Outline báo cáo tại `templates/project-context.md` (ví dụ: Hướng 1 về mối quan hệ X-Y; Hướng 2 về bối cảnh khách thể mục tiêu; Hướng 3 về vai trò biến trung gian/điều tiết).
- **Trục 2 (Quốc tế -> Trong nước):** Trong mỗi hướng nghiên cứu (hoặc tách tiểu mục riêng theo Outline báo cáo), đi từ dòng chảy nghiên cứu quốc tế đến các bằng chứng thực nghiệm tại Việt Nam.

### Kỹ thuật Tổng hợp theo luồng lập luận (Thay thế kiểu liệt kê)
- **KHÔNG** viết kiểu mỗi đoạn văn bắt đầu rập khuôn bằng *"Nghiên cứu của A (2020) cho thấy... Nghiên cứu của B (2021) cho thấy..."*.
- **HÃY** tổ chức từng đoạn theo một **luận điểm trung tâm**:
  1. Câu chủ đề nêu quy luật/xu hướng chung được nhiều học giả ghi nhận.
  2. Gom nhóm các tác giả cùng quan điểm trong cùng một mệnh đề trích dẫn, chỉ chọn lọc **tối đa 2 đến 3 trích dẫn** tiêu biểu, sát ngữ cảnh đề tài và sát nội dung bài báo gốc nhất, ví dụ: `(Tác giả A, 2022; Tác giả B và cộng sự, 2024)`.
  3. Chọn 1-2 công trình tiêu biểu nhất để phân tích sâu bối cảnh mẫu, phương pháp và phát hiện cụ thể.
  4. **Làm nổi bật tranh luận / mâu thuẫn học thuật** (nếu có): Dùng các từ nối học thuật sắc bén (*"Tuy nhiên, trái ngược với dòng nghiên cứu trên..."*, *"Nghịch lý thực nghiệm này gợi mở rằng..."*) để tạo tiền đề tự nhiên cho mô hình của nhóm.
- **Đoạn Tiểu kết (Synthesis):** Cuối mỗi hướng nghiên cứu lớn, viết 1 đoạn ngắn (3-4 câu) tóm tắt những điểm đã thống nhất và điểm còn bỏ ngỏ, dẫn mạch sang mục **Đánh giá chung và Khoảng trống nghiên cứu** (tham chiếu Ma trận 4 tầng tại `01-intro-and-gap.md`).

---

## 2. Quy trình viết Cơ sở lý thuyết nền tảng (Theory Justification)

Không chép lại định nghĩa sách giáo khoa một cách rời rạc. Với mỗi lý thuyết nền trong `templates/project-context.md`, triển khai chặt chẽ theo 4 lớp:

1. **Nguồn gốc & Định vị lý thuyết:** Tên đầy đủ (Tiếng Việt + Tiếng Anh trong ngoặc), tác giả sáng lập, năm công bố và lĩnh vực học thuật gốc.
2. **Các trụ cột / Cơ chế cốt lõi:** Giải thích gãy gọn 2-3 luận điểm nền tảng của lý thuyết (có thể chia tiểu ý `(a), (b), (c)` mạch lạc).
3. **Biện luận lựa chọn / Tích hợp lý thuyết (Theory Justification):**
   - Nếu đề tài dùng 1 lý thuyết chính trong nhiều lý thuyết ứng viên: So sánh trực diện phạm vi giải thích để chứng minh lý thuyết được chọn phù hợp nhất.
   - Nếu đề tài tích hợp 2 lý thuyết: Chỉ rõ **vai trò bổ trợ của từng lý thuyết** (Lý thuyết 1 giải thích cơ chế tác động chính nào; Lý thuyết 2 giải thích cơ chế kiểm soát/điều tiết/trung gian nào).
4. **Ánh xạ trực tiếp vào mô hình đề tài:** Kết thúc mỗi mục lý thuyết bằng một đoạn liên kết thẳng cơ chế của lý thuyết đó với từng biến số (`X`, `M`, `Y`) và từng giả thuyết (`H1`, `H2`, `H3`) của nghiên cứu.

---

## 3. Quy trình định nghĩa Khái niệm nghiên cứu (3 bước)

Với mỗi biến tiềm ẩn chính trong mô hình (`templates/project-context.md`), triển khai theo 3 bước mặc định (tác giả có thể linh hoạt mở rộng theo mạch lập luận):
1. **Dòng chảy khái niệm học thuật:** Trình bày 2-3 định nghĩa kinh điển và hiện đại từ các nguồn đã xác thực, cho thấy sự tiến hóa hoặc góc nhìn đa chiều của khái niệm.
2. **Phân tách cấu phần (nếu có):** Làm rõ các khía cạnh đo lường chính của khái niệm (tần suất, cường độ, nhận thức, kỹ năng, hành vi...).
3. **Tuyên bố khái niệm thao tác (Operational Definition):** Chốt rõ: *"Kế thừa quan điểm của [Tác giả], trong phạm vi nghiên cứu này, [Tên biến] được xác định là..."*. Nếu thuật ngữ tiếng Việt dễ gây hiểu nhầm sắc thái cảm tính, bổ sung 1 câu ghi chú làm rõ tính trung tính học thuật của thuật ngữ.

---

## 4. Công thức phát triển Mô hình & Giả thuyết nghiên cứu

### 4.1. Giới thiệu Mô hình nghiên cứu
- Viết 1 đoạn tổng hợp cách mô hình được kế thừa, điều chỉnh và mở rộng từ khoảng trống nghiên cứu cùng lý thuyết nền.
- Chèn vị trí sơ đồ chuẩn:
  `[CHÈN HÌNH x.x: Mô hình nghiên cứu đề xuất | Nguồn: Nhóm nghiên cứu đề xuất]`

### 4.2. Công thức 4 bước cho mỗi Giả thuyết trực tiếp hoặc trung gian
Mỗi giả thuyết triển khai thành 1-2 đoạn văn sâu sắc (dung lượng gợi ý 150-250 từ tùy thuộc vào độ phức tạp của cơ chế lý thuyết và bằng chứng thực nghiệm):
1. **Định vị biến số:** Nhắc lại bản chất và thuộc tính nổi bật của biến tác động.
2. **Cơ chế lý thuyết & Bằng chứng thực nghiệm:** Giải thích **TẠI SAO** biến A lại làm tăng/giảm biến B thông qua cơ chế của lý thuyết nền, kèm bằng chứng từ ít nhất 2-3 nghiên cứu trước trong kho tài liệu xác thực.
3. **Liên hệ bối cảnh khách thể:** Gắn cơ chế đó với đặc điểm kinh tế, tâm lý hoặc công nghệ của nhóm đối tượng khảo sát tại địa bàn nghiên cứu.
4. **Phát biểu giả thuyết (in đậm):** Chốt câu giả thuyết định hướng rõ chiều tác động.
   > **Giả thuyết H1 (+):** *[Biến X] có tác động tích cực đến [Biến Y] của [Đối tượng khảo sát tại địa bàn].*

### 4.3. Công thức mở rộng cho Giả thuyết Điều tiết có 2 cơ chế cạnh tranh (Competing / Two-Tailed Moderation)
Áp dụng khi biến điều tiết `M` có mâu thuẫn thực nghiệm trong tài liệu trước (có thể vừa kìm hãm vừa khuếch đại):
1. Nêu rõ kỳ vọng lý thuyết chính (ví dụ: cơ chế kìm hãm `H3a` dựa trên Lý thuyết nền).
2. Trình bày cơ chế cạnh tranh / nghịch lý thực nghiệm (ví dụ: cơ chế khuếch đại `H3b` dựa trên các nghiên cứu mới có kết quả ngược chiều).
3. Chốt tuyên bố phương pháp: Đặt giả thuyết kỳ vọng chính đồng thời chỉ rõ đề tài sử dụng **kiểm định hai phía (two-tailed)** để kiểm chứng khách quan cả hai chiều hướng trong bối cảnh thực địa.

### 4.4. Lập luận cho Các biến kiểm soát (Control Variables)
Nếu mô hình có biến kiểm soát trong `templates/project-context.md`, viết riêng 1 tiểu mục ngắn giải trình:
- **Lý do đưa vào mô hình:** Tách bạch tác động thuần túy của biến độc lập, kiểm soát yếu tố gây nhiễu (dẫn nguồn các nghiên cứu trước cũng kiểm soát các biến này).
- **Cách đo lường & Mã hóa:** Nêu rõ từng biến là biến giả (0/1) hay thang đo thứ bậc.
- **Lưu ý phương pháp luận:** Khẳng định rõ các biến kiểm soát đo lường đơn mục (single-item) không áp dụng các tiêu chí đánh giá mô hình đo lường phản ánh.
