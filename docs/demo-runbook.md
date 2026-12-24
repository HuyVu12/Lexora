# Runbook demo Lexora

Kịch bản trình diễn trực tiếp khoảng 10 phút, cách dựng môi trường và phương án dự phòng.
Trong buổi bảo vệ, slide 17 phát video 59 giây; kịch bản dưới đây dùng khi hội đồng muốn xem tận tay hoặc khi demo cho người dùng.
Mọi bước chính chạy offline; chỗ nào cần mạng hoặc model đều ghi rõ.

## 1. Câu chuyện

Chị Lan làm nhân sự ở công ty An Phú (giả định), bị hỏi về lương thử việc.
Anh Minh bên pháp chế có một bản quy định nội bộ đã scan.
Buổi demo cho thấy ba điều: máy chỉ đề xuất và người quyết định; mỗi câu trả lời mở được đúng câu gốc; không có căn cứ thì Lexora nói không biết.

## 2. Chuẩn bị (một lần trên mỗi máy)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[web,web-test,catalog,embeddings,ocr]"
cd frontend; npm install; npm run build; cd ..
```

- Bản chụp văn bản phải có trong `data/raw/vbpl/`; trên máy mới, chép thư mục này từ máy đã tải.
- OCR cần Tesseract 5 và dữ liệu `vie`; không có thì dùng bản DOCX ở bước 1.
- Tài liệu mẫu nằm trong `docs/demo-assets/` (đọc README ở đó trước).
- Chuẩn bị một tệp TXT chứa nguyên văn Điều 24-27 Bộ luật Lao động, mỗi Điều bắt đầu bằng "Điều N." trên một dòng.

## 3. Dựng store và chạy app

```powershell
$env:PYTHONPATH = 'src'
.venv\Scripts\python -m legal_ai.cli demo-build --store data/kb/demo-<ngày>.sqlite
.venv\Scripts\python -m legal_ai.web --store data/kb/demo-<ngày>.sqlite --port 8766
```

- `demo-build` in ra bốn tài khoản (`admin`, `phapche`, `nhansu`, `dev`) với mật khẩu ngẫu nhiên, chỉ in một lần; ghi lại ngay.
- Store mới chưa có kho tri thức, bộ câu hỏi hay bộ gold nào, nên không mở các trang Gold, Bộ câu hỏi và Kết quả khi demo.
- Trước buổi demo, đăng nhập `phapche`, nhập tệp Điều 24-27, duyệt và công bố thành kho "Bộ luật Lao động - thử việc".
  Khi duyệt, thêm quy phạm cho câu dẫn của Điều 25 ("chỉ được thử việc ... lần"), nếu không Lexora sẽ không trả lời được câu "Được thử việc mấy lần?".
- Sau đó tắt app và sao lưu store (mục 6).

## 4. Kịch bản

| Phút | Ai | Thao tác | Câu cần nói |
|---|---|---|---|
| 0-1 | - | Mở Tổng quan | "Chị Lan cần câu trả lời kiểm tra được, không chỉ nghe hợp lý." |
| 1-3 | `phapche` | Nhập văn bản, chọn tệp scan An Phú, bấm đọc OCR, soát trang, sửa dấu sai, tích xác nhận, tạo kho riêng tư mới | "Đây là tài liệu ảnh. Máy đọc trên máy này, và người phải soát trước khi dùng." |
| 3-5 | `phapche` | Trang duyệt: chỉ các ô màu, duyệt mục 2.2, sửa một ô bằng cách bôi đen, đánh dấu một câu không phải quy phạm; duyệt nhanh phần còn lại và công bố | "Máy đề xuất, người quyết định. Còn một mục chưa quyết định thì chưa công bố được." |
| 5-7 | `nhansu` | Cửa sổ ẩn danh, hỏi kho An Phú "Lương thử việc được trả bao nhiêu phần trăm?", mở trích dẫn | "Trả lời là chính câu đã duyệt, bấm một lần là thấy chỗ của nó." |
| 7-8 | `nhansu` | Cuộc trò chuyện mới với kho Bộ luật, hỏi "Lương thử việc tối thiểu là bao nhiêu phần trăm?" | "Quy định công ty ghi 80%, luật yêu cầu ít nhất 85%. Lexora đưa hai câu gốc, con người kết luận." |
| 8-9 | `nhansu` | Hỏi "Thưởng Tết được bao nhiêu?" | "Không có căn cứ trong kho thì Lexora từ chối, không đoán." |
| 9-10 | `nhansu` | Công cụ, Luật tại một ngày, mở Điều 26 (cần dữ liệu scope v3 trên máy) | "Luật thay đổi theo ngày; đây là phần nghiên cứu ĐK4 đang được đưa dần vào sản phẩm." |

Phần thêm nếu đã bật `--rules-model <model> --approve-claude` và đã chạy thử: dán bản DOCX An Phú vào Kiểm tra nội quy.
Tài liệu có bốn chỗ cố ý trái luật; công cụ gọi model nên có thể bỏ sót, và chưa được đánh giá.

## 5. Câu hỏi đã kiểm tra (24/12/2026, tách theo quy tắc, trích nguyên văn)

| Kho | Câu hỏi | Kết quả |
|---|---|---|
| Điều 24-27 | Lương thử việc tối thiểu là bao nhiêu phần trăm? | Điều 26 |
| Điều 24-27 | Thử việc tối đa bao lâu với công việc cần trình độ cao đẳng? | Điều 25 khoản 2 đứng đầu |
| Điều 24-27 | Được thử việc mấy lần? | Câu dẫn Điều 25 (nếu đã thêm quy phạm) |
| Điều 24-27 | Đang thử việc nghỉ ngang có phải báo trước không? | Điều 27 khoản 2 |
| Điều 24-27 | Thưởng Tết được bao nhiêu? | Từ chối |
| An Phú | Xem `docs/demo-assets/README.md` | |

Tránh hai câu này: "Công ty có được cho thử việc 2 lần không?" bị từ chối, còn "Thử việc được bao lâu?" trả về Điều 24 trước, không phải Điều 25.

## 6. Sao lưu và khôi phục

- Tắt app (Ctrl+C) rồi chép store: `Copy-Item data/kb/demo-<ngày>.sqlite data/kb/demo-<ngày>.backup.sqlite`.
- Trước giờ demo, chép bản sao lưu ra một tệp mới rồi chạy app với tệp đó; không chạy thẳng trên bản sao lưu.

## 7. Dự phòng

| Sự cố | Cách xử lý |
|---|---|
| OCR chậm hoặc không có Tesseract | Nhập bản DOCX của cùng tài liệu |
| Không có mạng, Claude Code hoặc 9Router không trả lời | Kịch bản chính không cần mạng hay model |
| Quên mật khẩu | Tạo quản trị mới: `python -m legal_ai.auth create-admin --store <store> --username <tên>` |
| App báo 503 | Chạy `npm run build` trong `frontend` |
| Bị hỏi về số liệu nghiên cứu | Dùng slide 9-15, không mở trang Kết quả |
| Mọi thứ hỏng | Phát `docs/defense/video/lexora-demo-only-vi.mp4` |

## 8. Kiểm tra trước giờ demo

- Đăng nhập được `phapche` và `nhansu`; `nhansu` thấy kho Bộ luật đã công bố.
- Hỏi lại từng câu ở mục 5 trên đúng store sẽ dùng.
- Đóng khung hướng dẫn trên các trang sẽ mở, để nội dung chính nằm ngay đầu màn hình.
- Trình duyệt ở 100% zoom, cửa sổ rộng ít nhất 1280 px.
- Tệp video MP4 không nằm trong Git: kiểm tra có trên máy chiếu.
