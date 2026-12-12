# Ngân hàng câu hỏi ôn tập cuối kỳ

Nguồn: [bảng QUIZZ](https://docs.google.com/spreadsheets/d/1hXYaeEOI6aOQprly2yYuPz-OfCtO0y9N9uOUSlfM3JA/edit?gid=0#gid=0). Thu thập ngày 12/12/2026, giữ thứ tự môn, bộ đề và câu hỏi trong nguồn.

## Danh sách môn

| Môn | Số bộ JSON | Số mục |
| --- | ---: | ---: |
| PHÁP LUẬT ĐẠI CƯƠNG | 6 | 565 |
| QUẢN TRỊ HỌC | 6 | 232 |
| TIN HỌC VĂN PHÒNG | 7 | 312 |
| KỸ NĂNG KHỞI NGHIỆP & LÃNH ĐẠO | 4 | 97 |
| KINH TẾ CHÍNH TRỊ MÁC - LÊNIN | 3 | 237 |
| TRIẾT HỌC MÁC - LÊNIN | 4 | 232 |
| CHỦ NGHĨA XÃ HỘI KHOA HỌC | 7 | 228 |
| LỊCH SỬ ĐẢNG CỘNG SẢN VIỆT NAM | 4 | 254 |
| TƯ TƯỞNG HỒ CHÍ MINH | 3 | 224 |
| **Tổng** | **44** | **2.381** |

## Cấu trúc và cách dùng

Mỗi thư mục mang tên một môn, mỗi tệp JSON chứa một mảng câu hỏi. Các chương gộp giữ nguyên theo nguồn, ví dụ `chuong1+2.json`; bài TEST cũng được giữ. ID bắt đầu từ 1 trong từng tệp. Nội dung HTML được đổi sang văn bản, giữ xuống dòng và công thức Excel, bỏ tiền tố A./B./C./D. bị lặp trong nội dung lựa chọn.

- Câu một đáp án: `id`, `question`, `options`, `correctAnswer` giống mẫu; `correctAnswer` là chữ cái. Nguồn có câu chỉ 2–3 lựa chọn hoặc tới 5 lựa chọn (A–E), giữ nguyên số lượng.
- 16 câu nhiều đáp án: `correctAnswer` là mảng chữ cái, thêm `questionType: "multiple_select"`.
- Đã xóa 6 mục không có đáp án (5 câu mở và 1 khảo sát) theo yêu cầu. Ngân hàng sau gộp có 2.381 câu; script chuyển đổi cũng loại các mục không có đáp án để chúng không xuất hiện lại khi tái tạo.
- 25 hình minh họa: trường `images` có `target` (`question` hoặc chữ cái lựa chọn), `path` và `url` gốc. `path` tính từ thư mục `Ngan_Hang_Cau_Hoi`, không tính từ thư mục môn. Hình được lưu trong `images/`.

Trang `app/index.html` đã nối đủ 9 môn trong ngân hàng. Các câu nhiều đáp án hiển thị ô tích: chọn các lựa chọn, rồi nhấn **Xác nhận đáp án** để chấm. Chỉ tính đúng khi chọn đủ đáp án đúng và không chọn thừa; các câu sai được đưa vào vòng ôn lại. Giao diện hỗ trợ lựa chọn E. Phần hiển thị hình minh họa chưa được tích hợp vào giao diện.

## Kiểm tra và truy xuất nguồn

Đã đối chiếu đủ 44 liên kết với bảng tính, số câu từng bộ sau khi loại 6 mục không có đáp án, chỉ số đáp án với lựa chọn, ID liên tục và đọc lại toàn bộ JSON sau khi ghi. Đáp án lấy nguyên từ nguồn Wayground, đối chiếu trực quan câu đầu Pháp luật chương 1 (C). Chưa thẩm định chuyên môn hoặc sửa các đáp án có thể sai của tác giả nguồn.

- [Danh sách nguồn và số lượng](../sources/conversion_report.json).
- [Danh sách câu nhiều đáp án](../sources/special_cases.json).
- Dữ liệu nguồn được lưu trong `../sources/raw/`, bảng tính gốc trong `../sources/spreadsheet.json`.
- Có thể tái tạo JSON bằng `python3 scripts/convert_quizzes.py` từ thư mục dự án. Hai script tải nguồn và ảnh cần kết nối mạng.

Đã gộp hai môn từ bộ mẫu cũ và xóa 8 tệp cũ: bỏ qua 407 câu trùng, bổ sung 5 câu (1 Lịch sử Đảng, 4 Tư tưởng Hồ Chí Minh); loại 2 câu trùng sẵn trong ngân hàng mới. Xem [báo cáo gộp](../sources/merge_report.json). Các khác biệt đáp án được ghi lại trong báo cáo, giữ đáp án bộ mới khi gộp.
