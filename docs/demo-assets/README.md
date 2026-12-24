# Tài liệu mẫu cho buổi demo

Quy định nội bộ của một công ty giả định, dùng để trình diễn nhập tài liệu không chia theo Điều.
Công ty và mọi quy định trong tài liệu đều được đặt ra cho buổi demo.

| Tệp | Dùng để |
|---|---|
| `quy-dinh-noi-bo-an-phu.docx` | Nhập nhanh, không cần OCR; dùng cho cả công cụ Kiểm tra nội quy |
| `quy-dinh-noi-bo-an-phu-scan.pdf` | Trình diễn OCR: trang chỉ có ảnh, không có lớp chữ |

Dựng lại hai tệp: `.venv\Scripts\python scripts/build_demo_document.py`.

## Câu hỏi đã thử (kho tạo từ tài liệu này, chế độ trích nguyên văn)

| Câu hỏi | Kết quả |
|---|---|
| Lương thử việc được trả bao nhiêu phần trăm? | mục 2.2 |
| Đi muộn bị phạt thế nào? | mục 5.1 |
| Làm thêm giờ được trả bao nhiêu? | mục 4.2, rồi mục 4.1 |
| Công ty có hỗ trợ mua nhà không? | từ chối vì không có căn cứ |

Tránh câu "Xin nghỉ phép phải báo trước mấy ngày?": tài liệu có mục 3.2 nhưng Lexora trả lời không đủ căn cứ.

## Bốn chỗ cố ý trái Bộ luật Lao động 2019

| Mục | Nội dung | Căn cứ đối chiếu |
|---|---|---|
| 2.2 | Lương thử việc 80% | Điều 26: ít nhất 85% |
| 3.1 | Nghỉ phép 10 ngày một năm | Điều 113 khoản 1: 12 ngày khi làm đủ 12 tháng trong điều kiện bình thường |
| 4.2 | Làm thêm ngày thường trả 120% | Điều 98 khoản 1: ít nhất 150% |
| 5.1 | Phạt tiền khi đi muộn | Điều 127 khoản 2: cấm phạt tiền thay việc xử lý kỷ luật |

Kho tri thức chỉ trích lại đúng điều tài liệu nói, không tự đánh giá đúng sai; so với luật là việc của công cụ Kiểm tra nội quy.
Công cụ đó gọi model, nên cần bật cờ và chạy thử trước buổi demo; tới nay mới kiểm tra rằng bước tìm offline đưa đúng bốn điều luật trên vào danh sách đối chiếu.
Mục 5.1 được viết là "phạt tiền ... thay cho xử lý kỷ luật" vì với câu ngắn hơn ("phải nộp phạt 200.000 đồng cho mỗi lần vi phạm") bước tìm không đưa ra Điều 127; đây là giới hạn thật của công cụ, nên nói thẳng nếu được hỏi.
OCR có thể sai dấu: lần thử ngày 24/12/2026 sai hai chữ ("GIẢ ĐỊNH", "bố trí"), là dịp để chỉ ra bước soát trang.
