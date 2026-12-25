# Nhập tài liệu nội bộ không chia theo Điều

Trạng thái: đã triển khai 24/12/2026 (`lexora-plain-parser-v1`), có test và đã thử trọn luồng với một PDF scan giả định.

## Vì sao

Quy định và quy trình nội bộ thường đánh số “1.”, “1.1” hoặc viết thành đoạn.
Trước đây trang Nhập văn bản từ chối các tài liệu này vì không có dòng “Điều 1.”.

## Khi nào dùng

- Chỉ khi nhập vào kho tri thức, và chỉ khi văn bản không có Điều nào.
- Một dòng như “Điều 1 Phạm vi” (thiếu dấu chấm) vẫn báo lỗi như cũ, vì đó là văn bản luật cần sửa tiêu đề.
- Corpus nghiên cứu, `build-pilot` và mọi lượt chạy DK1-DK4 vẫn dùng `lexora-parser-v2`, không thay đổi.

## Cách tách

| Trong tài liệu | Nhãn đơn vị | Hiển thị |
|---|---|---|
| “Phần I”, “I.”, “A.” | `phan-i`, `phan-a` | phần I, phần A |
| “Chương 1” | `chuong-1` | chương 1 |
| “3.”, “3)”, “3.1”, “Mục 3” | `muc-3`, `muc-3.1` | mục 3, mục 3.1 |
| “a)”, “a.” | `diem-a` | điểm a |
| Chữ không có số | `doan-1`, `doan-2` | đoạn 1, đoạn 2 (Lexora đặt số, tối đa 8 dòng hoặc 1500 ký tự) |

- Ba cấp đầu dùng lại loại đơn vị `article`, `clause`, `point` của hợp đồng dữ liệu, nên duyệt, công bố và trích dẫn không đổi; cấp sâu hơn nằm trong chữ của cấp ba.
- Một số chỉ mở mục mới khi nối tiếp danh sách của nó; nếu không, dòng đó ở lại trong mục trước và được báo ở cuối trang duyệt.
- Không có chữ nào bị bỏ: phần trước mục đầu tiên và phần giữa tiêu đề với mục con cũng thành đoạn để duyệt.
- Dòng bị PDF hoặc OCR ngắt giữa câu được nối lại bằng một dấu cách trước khi tính vị trí trích dẫn; văn bản gốc vẫn được giữ trong bản nháp (`raw_text`).

## Giới hạn

- Số thứ tự tự động của Word không nằm trong chữ của tệp DOCX. Từ 25/12/2026 Lexora tính lại các số này như Word hiển thị (`ingestion/docx_text.py`: nhiều cấp, theo style, bắt đầu lại, danh sách dùng chung định nghĩa) và ghi vào trước mỗi dòng; dấu đầu dòng và kiểu số lạ được để trống, không đoán.
- Tải lại một tệp Word đã nhập trước đó sẽ cho chữ khác (có thêm số), nên Lexora coi là tài liệu mới và chỉ cảnh báo trùng tên.
- Bảng biểu được đọc thành các dòng chữ, không giữ cột.
- Dòng ngắt trước một chữ viết hoa không được nối.
- Kho riêng tư vẫn không gửi nội dung cho AI, chỉ tách bằng quy tắc.
