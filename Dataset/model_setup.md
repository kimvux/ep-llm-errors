# Model setup

Cập nhật: 2026-12-09. File này ghi cấu hình của các model dùng để sinh test, để điền vào bài báo (`[model identifier and version]`, `[interface]`, `[observable decoding settings]`) và vào `run_log.csv`.

## Thiết kế

Nhóm đã chốt 2 model ở hai đầu năng lực (2026-12-09): một model đóng bản mạnh chạy trên web miễn phí và một model nhỏ chạy local. Pilot trên ChatGPT ra 0 lỗi theo bản chấm nháp, nên model nhỏ được thêm vào để có lỗi mà phân tích.

| | Model 1 | Model 2 |
|---|---|---|
| Model | Claude Sonnet 5.5 | `qwen3.5:4b` |
| Loại | Model đóng, bản mạnh | Open-weight, 4,2 tỉ tham số |
| Giao diện | claude.ai (web, gói Free), chạy tay | Ollama API, chạy local bằng script |
| Đã dùng cho | Chưa chạy run nào | Chưa chạy run nào (một lần thử trong ứng dụng, xem `Result/Pilot/test_ollama.md`) |

Không dùng ChatGPT cho Main: gói miễn phí không hiển thị model đang trả lời và có thể tự chuyển sang model nhỏ hơn khi hết lượt, còn API hoặc gói Plus thì nhóm không có kinh phí. Vì không xác minh được model, bài báo không ghi tên model cụ thể cho các run trên ChatGPT.

## Model 1: Claude Sonnet 5.5

- Giao diện claude.ai hiển thị model đang chọn trong ô chọn model. Ghi tên đúng như ô chọn hiển thị.
- Gói Free giới hạn số tin nhắn: 45 run × 2 stage là 90 tin, phải chia ra nhiều buổi.
- Không dùng Claude để chấm output của Sonnet; hai người chấm Main là người.

## Pilot trên ChatGPT (2026-11-24)

- 9 run P01–P03 chạy trên ChatGPT web. Các file run ghi "GPT-6", nhưng giao diện không cho biết model đang trả lời nên tên này **chưa được xác minh**.
- Chưa có trong các file run: phiên bản con, chế độ suy nghĩ, trạng thái của tìm kiếm web và memory.
- Các run P01 có link tài liệu kèm `utm_source=chatgpt.com`, có vẻ tìm kiếm web đã bật.
- Pilot chỉ dùng để thử protocol và rubric, không gộp với số liệu Main.

## Model 2: qwen3.5:4b

Thông tin đọc từ `ollama show`, `ollama list` và `/api/tags` ngày 2026-12-07.

| Mục | Giá trị |
|---|---|
| Tên trong Ollama | `qwen3.5:4b` |
| Digest | `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04` |
| ID ngắn | `d8b0f5e9760c` |
| Kiến trúc | `qwen35`, 4,2B tham số, có thêm bộ xử lý ảnh 333,5M (không dùng) |
| Lượng tử hóa | Q4_K_M |
| Dung lượng | 3.324.173.934 byte |
| Context tối đa của model | 262144 |
| Context khi chạy | 16384, đặt trong Settings của ứng dụng Ollama (không dùng biến `OLLAMA_CONTEXT_LENGTH`) |
| Giấy phép | Apache 2.0 |
| Ngày tải | 2026-12-07 |
| Nơi lưu | `D:\Tools\OllamaModels` (biến `OLLAMA_MODELS`) |

**Tham số sinh mặc định** (giữ nguyên, không chỉnh):

| Tham số | Giá trị |
|---|---|
| temperature | 1 |
| top_p | 0.95 |
| top_k | 20 |
| presence_penalty | 1.5 |
| seed | không đặt (ngẫu nhiên) |

**Thinking:** model hỗ trợ, mặc định bật. **Đã chốt: tắt** (2026-12-09). Script gửi `"think": false` trong mọi request. Settings của ứng dụng Ollama không có mục này; chế độ được chọn mỗi lần chạy.

- Nếu tắt: mở chat bằng `ollama run qwen3.5:4b --think=false`, hoặc gõ `/set nothink` trong chat trước khi dán prompt Stage 1. Qua API thì gửi `"think": false`.
- Nếu bật: mở chat bằng `ollama run qwen3.5:4b --think=true`, hoặc gõ `/set think`. Context 16384 đã đủ chỗ cho phần suy nghĩ của Stage 1 và Stage 2.
- Chọn chế độ nào thì giữ nguyên cho mọi run.

**Môi trường chạy:**

| Mục | Giá trị |
|---|---|
| Ollama | 0.40.21, tự động cập nhật đã tắt để giữ nguyên phiên bản |
| Settings khác của Ollama | Cloud tắt (chỉ chạy model local), Expose to network tắt (chỉ nghe trên localhost) |
| GPU | NVIDIA GeForce RTX 3050 6GB Laptop GPU, driver 616.64 |
| Bộ nhớ hệ thống | 27,7 GB |
| Hệ điều hành | Windows 11 Home 10.0.22631 |
| Thực thi | 100% GPU, 3,6 GB bộ nhớ GPU ở context 16384, khoảng 70–80 token/giây (đo bằng câu thử ngắn, thinking tắt) |

## Quy tắc khi chạy một run: Claude Sonnet 5.5

1. Trước mỗi buổi, kiểm tra trong Settings của claude.ai:
   - web search tắt;
   - thinking: claude.ai **không cho tắt** thinking với Sonnet 5.5 (xác nhận 2026-12-12). Để mặc định, ghi `Thinking: on` và mức effort nếu giao diện hiển thị;
   - memory tắt, hoặc dùng chat ẩn danh nếu có;
   - phần preferences cá nhân để trống, style để mặc định.
2. Mỗi run là một cuộc chat mới, không đặt trong Project. Chọn Sonnet 5.5 trong ô chọn model trước khi gửi.
3. Gửi prompt Stage 1 nguyên văn theo [protocol v0.2](protocol_v0.2.md), kèm contract chép đúng từ [requirements.md](requirements.md), và chờ trả lời xong. Sau đó gửi prompt Stage 2 trong cùng cuộc chat.
4. Nếu hết lượt giữa Stage 1 và Stage 2, chờ đến khi được gửi tiếp rồi gửi Stage 2 **trong cùng cuộc chat**; ghi chú việc này và thời điểm vào file run. Không mở chat mới cho run đó.
5. Copy câu trả lời bằng nút copy để giữ nguyên markdown. Không sửa gì trong câu trả lời.
6. Dán vào file đã tạo sẵn trong `Result/Main/sonnet/` (hoặc `Result/FormatCheck/sonnet/`) và điền các dòng còn trong ngoặc vuông: tên model đúng như ô chọn hiển thị, trạng thái web search, extended thinking, memory, giờ bắt đầu và kết thúc. Các bước chi tiết nằm trong [Runner/README.md](Runner/README.md).
7. Nếu giao diện báo đã chuyển sang model khác, hoặc tên trong ô chọn thay đổi giữa các buổi, ghi lại; run chạy trên model khác bị loại và chạy lại.

## Quy tắc khi chạy một run: qwen3.5:4b

Chạy bằng script [Runner/run_qwen.py](Runner/run_qwen.py); các bước nằm trong [Runner/README.md](Runner/README.md).

1. Mỗi run là một danh sách tin nhắn mới gửi qua `/api/chat`: Stage 1 trước, sau đó Stage 2 kèm Stage 1 và câu trả lời của nó.
2. Mỗi request gửi `"think": false`, `"stream": false` và `"options": {"num_ctx": 16384}`. Các tham số sinh khác là mặc định của model (bảng trên).
3. Trước khi chạy, script kiểm tra phiên bản Ollama là 0.40.21 và digest bắt đầu bằng `d8b0f5e9760c`; sai thì dừng. Nếu cố ý đổi phiên bản, ghi thay đổi vào file này rồi sửa hằng số trong script.
4. Run có `done_reason` khác `stop` hoặc câu trả lời rỗng là lỗi kỹ thuật: script chạy lại trong cuộc chat mới, tối đa 3 lần, và giữ bản ghi thô của mọi lần thử trong `raw/`.
5. Khi chạy trong ứng dụng thay vì script (chỉ lần thử `P01-Q-T0`), context lấy từ Settings của ứng dụng; kiểm tra bằng `ollama ps` (CONTEXT 16384, PROCESSOR 100% GPU).

## Còn chờ quyết định

- [x] Chốt số model: 2, là Claude Sonnet 5.5 (claude.ai Free) và `qwen3.5:4b` (2026-12-09).
- [x] Chốt chế độ thinking (2026-12-09): tắt cho cả hai model. Sửa 2026-12-12: chỉ qwen tắt được; Sonnet 5.5 trên claude.ai luôn bật thinking, nên mọi run Sonnet chạy với thinking bật. Bài báo phải nêu điều kiện khác nhau này.
- [ ] Format check Sonnet 5.5 trên P01–P03 (`P01-S-F` … `P03-S-F`), file đã tạo sẵn trong `Result/FormatCheck/sonnet/`.
- [ ] Format check qwen bằng script trên P01–P03 (`P01-Q-F` … `P03-Q-F`). Lần thử `P01-Q-T0` (`Result/Pilot/test_ollama.md`) dùng ứng dụng và bật thinking, không tính.
- [ ] Khi viết về pilot trong bài báo, ghi "ChatGPT (web), model không được hiển thị", không ghi GPT-6. Các file run pilot giữ nguyên vì đã có hash trong MANIFEST.
