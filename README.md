# Ngân hàng ôn tập PKA

9 môn học, 44 bộ JSON, **2.381 câu hỏi** và 25 hình minh họa.

## Chạy giao diện

Tại thư mục dự án:

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

Mở [giao diện ôn tập](http://127.0.0.1:8765/app/index.html). Cần phục vụ từ thư mục dự án để giao diện đọc được ngân hàng. 16 câu nhiều đáp án dùng ô tích và nút **Xác nhận đáp án**.

## Cấu trúc

| Thư mục | Nội dung |
| --- | --- |
| `app/` | Giao diện làm bài |
| `Ngan_Hang_Cau_Hoi/` | JSON theo tên môn, chương và hình minh họa |
| `scripts/` | Tải dữ liệu, chuyển đổi, kiểm tra |
| `sources/` | Dữ liệu nguồn và báo cáo đối chiếu |

Chi tiết định dạng nằm trong [hướng dẫn ngân hàng](Ngan_Hang_Cau_Hoi/README.md).

## Kết quả gộp bộ cũ

| Môn | Câu cũ đã đối chiếu | Bỏ qua câu trùng | Bổ sung | Tổng sau gộp |
| --- | ---: | ---: | ---: | ---: |
| Lịch sử Đảng Cộng sản Việt Nam | 205 | 204 | 1 | 254 |
| Tư tưởng Hồ Chí Minh | 207 | 203 | 4 | 224 |

Đã loại thêm 2 câu trùng sẵn trong ngân hàng mới và đánh lại ID liên tục trong từng tệp. Câu giống nhau nhưng đảo thứ tự lựa chọn được nhận diện qua nội dung. Các trường hợp khác lỗi gõ hoặc cách diễn đạt đã được đối chiếu thủ công; không gộp “dân là chủ” với “dân làm chủ”. Nếu hai nguồn khác đáp án, giữ bản mới và ghi chênh lệch để kiểm tra sau. Chưa thẩm định chuyên môn đáp án.

8 tệp JSON cũ đã được xóa sau khi kiểm tra tất cả 412 câu đều được bổ sung hoặc có câu tương ứng trong ngân hàng. [Báo cáo gộp](sources/merge_report.json) lưu ánh xạ từng câu cũ tới tệp và ID hiện tại; [câu bổ sung](sources/local_additions.json) được giữ để tái tạo ngân hàng mà không cần bộ cũ.

## Tái tạo và kiểm tra

```bash
python3 scripts/convert_quizzes.py
python3 scripts/test_bank.py
node scripts/test_multiple_answers.cjs
```

Script chuyển đổi giữ các câu bổ sung, loại câu không có đáp án và lọc trùng hai môn đã gộp. Dữ liệu nguồn gốc ở `sources/raw/` được giữ để truy xuất và tái tạo; báo cáo số câu hiện tại nằm ở `sources/conversion_report.json`.
