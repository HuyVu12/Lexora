# Tạo phẩm ngoài Git, sao lưu và khôi phục

Mọi thứ không nằm trên GitHub (dữ liệu, các lượt chạy, model, video bảo vệ, `.my_docs/`, store của app) được sao lưu bằng `scripts/backup_artifacts.py`.
Một số tạo phẩm trong đó tốn tiền gọi model hoặc nhiều giờ máy để tạo lại, nên phải được sao lưu thay vì chạy lại.
Bản sao lưu chính nằm trên Google Drive: `G:\My Drive\Lexora-artifacts`.

## Sao lưu

```powershell
python scripts/backup_artifacts.py --dest "G:/My Drive/Lexora-artifacts"   # Google Drive (Drive for desktop tự tải lên)
python scripts/backup_artifacts.py                                          # bản phụ trên máy, ~/Lexora-artifacts
python scripts/backup_artifacts.py --dry-run                                # chỉ liệt kê
```

Script chép mọi tệp chưa được Git theo dõi hoặc bị `.gitignore` bỏ qua (`git ls-files --others`), trừ những thứ cài lại được từ repo (`.venv/`, `frontend/node_modules/`, `frontend/build/`, `frontend/.svelte-kit/`) và tệp bí mật (`.env`, `.my_key*`).
Script cũng chép bộ nhớ Claude Code của dự án (`~/.claude/projects/C--Users-T14S-Desktop-Lexora/memory`) vào `claude-memory/`.
Mỗi lần chạy, script còn ghi `lexora.bundle`, một git bundle của mọi nhánh cục bộ, để khôi phục mã nguồn mà không cần GitHub.
Tệp SQLite được chép qua API sao lưu của SQLite nên vẫn nhất quán khi đang có tiến trình ghi.
Chỉ chép tệp mới hoặc đã đổi; không tệp nào trong bản sao lưu bị xóa, nên tệp lỡ xóa trong repo vẫn còn ở đó.
`manifest.json` ghi kích thước, mtime và SHA-256 của từng tệp đã chép.
Chạy lại sau mỗi lượt gọi model, lượt mã hóa dài hoặc khi có video mới.

### Bí mật (chỉ lưu dạng mã hóa)

`.env` (key 9Router, Lightning) và `~/.ssh` (key vào VM GCP `gcp` và Lightning Studio `lightning`) được mã hóa AES-256 bằng OpenSSL (có sẵn trong Git Bash) vào `secrets/` của bản sao lưu.
Mật khẩu không nằm trong bản sao lưu; giữ nó trong trình quản lý mật khẩu.
Chạy lại khi một key thay đổi (Git Bash, ở thư mục repo; lệnh hỏi mật khẩu):

```bash
D="/g/My Drive/Lexora-artifacts/secrets"; mkdir -p "$D"
openssl enc -aes-256-cbc -pbkdf2 -iter 600000 -salt -in .env -out "$D/env.enc"
tar -C ~ -cf - .ssh | openssl enc -aes-256-cbc -pbkdf2 -iter 600000 -salt -out "$D/ssh.tar.enc"
```

## Khôi phục trên máy khác

Cần: Git, Python 3.11 trở lên (đang dùng 3.14), Node.js 24, Google Drive for desktop đã đồng bộ `Lexora-artifacts`.

1. Lấy mã nguồn, từ GitHub hoặc từ bundle nếu GitHub không dùng được:

   ```powershell
   git clone https://github.com/HuyVu12/Lexora.git
   # hoặc: git clone "G:/My Drive/Lexora-artifacts/lexora.bundle" Lexora; cd Lexora; git remote set-url origin https://github.com/HuyVu12/Lexora.git
   cd Lexora
   ```

2. Chép tạo phẩm về đúng đường dẫn trong repo (mọi thứ trừ `manifest.json`, `lexora.bundle`, `secrets/`, `claude-memory/`):

   ```powershell
   robocopy "G:\My Drive\Lexora-artifacts" . /E /XF manifest.json lexora.bundle HUONG-DAN-KHOI-PHUC.md /XD secrets claude-memory
   ```

   Bộ nhớ Claude Code: chép `claude-memory/` vào `~/.claude/projects/<thư mục repo, mỗi `:` `\` `/` thay bằng `-`>/memory` (ví dụ `C--Users-T14S-Desktop-Lexora`).

3. Giải mã bí mật (Git Bash, ở thư mục repo; lệnh hỏi mật khẩu):

   ```bash
   S="/g/My Drive/Lexora-artifacts/secrets"
   openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -in "$S/env.enc" -out .env
   openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -in "$S/ssh.tar.enc" | tar -C ~ -xf -
   ```

4. Cài môi trường và dựng giao diện (mục Commands trong `CLAUDE.md`):

   ```powershell
   python -m venv .venv; .venv\Scripts\python -m pip install -e ".[web,web-test,catalog,embeddings]"
   cd frontend; npm install; npm run build; cd ..
   ```

   Tùy chọn: OCR (`winget install --id UB-Mannheim.TesseractOCR`, thêm `vie.traineddata`, `pip install -e ".[ocr]"`), OpenVINO (`pip install -e ".[openvino]"`).
   Claude Code (`claude`) phải được cài và đăng nhập cho các lệnh có `--approve-claude`.

5. Kiểm tra:

   ```powershell
   .venv\Scripts\python -m unittest discover -s tests
   .venv\Scripts\python -m legal_ai.web --store data/kb/<store>.sqlite --port 8766
   ssh gcp; ssh lightning   # key đã giải mã ở bước 3
   ```

Bộ đệm vector được khóa theo model, revision, mã băm trọng số, độ dài tối đa và mã băm của chữ, nên chép về là dùng lại được ngay.
Nếu nghi tệp hỏng, so SHA-256 của nó với `manifest.json`.

## Tạo phẩm tốn kém

| Đường dẫn | Nội dung | Chi phí để tạo lại |
|---|---|---|
| `models/bge-m3-vectors.sqlite` | Bộ đệm vector BGE-M3 của mọi bản ghi và câu hỏi đã chạy | Nhiều giờ CPU, khoảng 1 giờ trên GPU Iris Xe cho mỗi biến thể kho |
| `experiments/runs/kb-scope-v3-sonnet` | Kho quy phạm corpus v3, Claude Sonnet 5.5, 863 lô | 16,97 USD |
| `experiments/runs/kb-keys-gen-pilot-sonnet` | Khóa tìm kiếm do Sonnet soạn, 520 lô, 2.434 đơn vị | 14,38 USD |
| `experiments/runs/kb-scope-v1-gpt-oss-120b`, `kb-scope-v2-gpt-oss-120b` và các `kb-scope-v1-*` | Kho quy phạm do gpt-oss-120b và các model so sánh trích qua 9Router | Lượt gọi 9Router, hiện hay lỗi 503 |
| `experiments/runs/relations-v2-sonnet` | Đồ thị quan hệ giữa các Điều, 711 lượt Sonnet | Lượt gọi Claude Code |
| `experiments/runs/dryrun-cases-v1`, `dryrun-conflict-v1` và các thư mục `answers-*`, `judge*` | Câu trả lời Haiku, gpt-oss và điểm giám khảo Sonnet của các lượt chạy thử | Khoảng 1.700 lượt Claude Code |
| `experiments/runs/kb-inherit-2026-11-23` | Kho dẫn xuất với `claims-inherit-v1` và `kb-validator-v4` | Offline, vài phút |
| `data/raw` | Bản chụp văn bản đã tải từ vbpl.vn | Lượt tải mạng cần duyệt từng văn bản |
| `data/kb/research-scope-v3-20261111.sqlite` và các store khác | Corpus đã khóa, store của app | Dựng lại từ bản chụp, mã phiên bản phải khớp |
