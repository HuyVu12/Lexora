# Tìm kiếm ngữ nghĩa bằng BGE-M3 chạy trên Lightning Studio

## Đây là gì

Tìm kiếm ngữ nghĩa của hỏi đáp dùng mô hình BAAI/bge-m3 chạy cục bộ trên một Lightning AI Studio (CPU), thay cho Gemini qua 9Router.
Lý do: gói miễn phí của Google nay trả HTTP 403, và máy GCP e2-micro (1 GB RAM) không chứa nổi mô hình.
Studio chạy `scripts/lightning/embed_server.py`, một dịch vụ `POST /v1/embeddings` tương thích OpenAI, chỉ nghe trên 127.0.0.1 và cần token bearer.
Máy GCP nối tới dịch vụ qua một đường hầm SSH (`deploy/lexora-embed-tunnel.service`), nên ứng dụng web gọi `http://127.0.0.1:8790`.
Khi Studio tắt, lời gọi lỗi `provider_unavailable` và hỏi đáp tự quay về tìm theo từ khóa.

## Thiết lập một lần

Trên Studio, chạy `bash scripts/lightning/install_on_studio.sh --show-token` trong thư mục dự án.
Lệnh này thêm một khối giữa hai dòng `# >>> lexora-embed >>>` và `# <<< lexora-embed <<<` vào `.lightning_studio/on_start.sh`, tạo file token (quyền 600) nếu chưa có, và chỉ in token khi có `--show-token`.
Chạy lại lệnh không đổi gì thêm.
Trên máy GCP, đăng nhập bằng tài khoản dịch vụ `lexora` và tạo khóa riêng: `ssh-keygen -t ed25519 -f ~/.ssh/lexora-lightning -N ""`.
Người dùng thêm nội dung `~/.ssh/lexora-lightning.pub` vào Lightning, mục Account settings, SSH keys.
Thêm vào `~lexora/.ssh/config` một mục `Host lightning` với `HostName`, `User` và `Port` giống mục `lightning` đang dùng trên máy cá nhân, kèm `IdentityFile ~/.ssh/lexora-lightning`.
Chạy `ssh lightning true` một lần (khi Studio đang bật) để xác nhận khóa máy chủ.
Trong `.env` của Lexora trên máy GCP đặt `LIGHTNING_EMBED_URL=http://127.0.0.1:8790` và `LIGHTNING_EMBED_KEY=<token>`.
Sao `deploy/lexora-embed-tunnel.service` vào `/etc/systemd/system/`, rồi `systemctl daemon-reload` và `systemctl enable --now lexora-embed-tunnel`.
Khởi động lại ứng dụng web với `--embedding-endpoint lightning --approve-lightning` (xem `docs/deploy-gcp.md` cho các cờ còn lại).

## Dùng hằng ngày

Bật Studio trên máy CPU khi cần tìm kiếm ngữ nghĩa; `on_start.sh` tự khởi động dịch vụ và ghi nhật ký vào `~/lexora-embed.log`.
Dịch vụ tự dừng Studio sau 60 phút không có yêu cầu nhúng, trừ khi Studio đang chạy việc khác của Lexora (lệnh chứa `legal_ai.cli`, `rerank_lightning` hoặc `embed_lightning`).
Kiểm tra bằng `curl http://127.0.0.1:8790/health` trên máy GCP: có mô hình, revision, sha256 trọng số, thời gian chạy, số yêu cầu và số giây rảnh.
Dịch vụ không ghi nội dung văn bản, chỉ ghi giờ, số lượng và thời lượng.

## Người dùng thấy gì khi Studio tắt

Hỏi đáp vẫn chạy bằng tìm theo từ khóa, kết quả ghi `mode: lexical` với lý do `embedding_error`.
Không có thông báo lỗi và không mất câu trả lời có căn cứ.

## Lưu ý

Câu hỏi đầu tiên sau khi một kho tri thức có nội dung mới sẽ nhúng các đoạn văn của kho đó, nên chậm hơn hẳn (CPU, mỗi lô tối đa 64 đoạn).
Vector được lưu trong kho SQLite theo mô hình và hash văn bản, nên mỗi đoạn chỉ nhúng một lần.
Ngưỡng tương đồng tối thiểu của BGE-M3 là 0.60 (Gemini giữ 0.72), vì điểm của BGE-M3 dồn vào khoảng 0.55 đến 0.72.
Chi phí: Studio CPU chỉ tính khi đang bật; tự dừng sau 60 phút rảnh giữ chi phí thấp.
