# Model setup

Cập nhật: 2026-12-07. File này ghi cấu hình của các model dùng để sinh test, để điền vào bài báo (`[model identifier and version]`, `[interface]`, `[observable decoding settings]`) và vào `run_log.csv`.

## Thiết kế

Nhóm dự kiến dùng 2 model ở hai đầu năng lực. Pilot chạy trên GPT-6 và ra 0 lỗi theo bản chấm nháp, nên model 2 là một model nhỏ chạy local, để có lỗi mà phân tích. Số model và tên model 2 còn chờ nhóm chốt.

| | Model 1 | Model 2 (ứng viên) |
|---|---|---|
| Model | GPT-6 | `qwen3.5:4b` |
| Loại | Model đóng, bản mạnh | Open-weight, 4,2 tỉ tham số |
| Giao diện | ChatGPT (web) | Ollama, chạy local |
| Đã dùng cho | Pilot P01–P03, 9 run, 2026-11-24 | Chưa chạy run nào |

## Model 1: GPT-6

- Chưa có trong các file run: phiên bản con, chế độ suy nghĩ, trạng thái của tìm kiếm web và memory.
- Các run pilot P01 có link tài liệu kèm `utm_source=chatgpt.com`, có vẻ tìm kiếm web đã bật. Trước khi chạy Main phải tắt tìm kiếm web và memory, và ghi lại trạng thái này cho từng run.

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

**Thinking:** model hỗ trợ, mặc định bật. Chưa chốt. Settings của ứng dụng Ollama không có mục này; chế độ được chọn mỗi lần chạy.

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

## Quy tắc khi chạy một run

1. Mỗi run là một cuộc chat mới: `ollama run qwen3.5:4b`. Bắt đầu run mới bằng `/bye` rồi mở lại.
2. Gửi prompt Stage 1 nguyên văn theo [protocol v0.2](protocol_v0.2.md) và chờ trả lời xong. Sau đó gửi prompt Stage 2 trong cùng cuộc chat.
3. Trước run đầu tiên mỗi buổi, chạy `ollama ps` và kiểm tra cột CONTEXT là 16384, PROCESSOR là 100% GPU. Nếu Ollama được cập nhật hoặc cài lại, kiểm tra lại mục Context length trong Settings.
4. Lưu kết quả theo mẫu `Result/Pilot/example_pilot.md`. Phần Model ghi `qwen3.5:4b (d8b0f5e9760c, Q4_K_M, Ollama 0.40.21)`, kèm chế độ thinking, context và ngày chạy.
5. Nếu đổi phiên bản Ollama hoặc tải lại model, chạy lại `ollama list` và `ollama --version`, rồi ghi thay đổi vào file này.

## Còn chờ quyết định

- [ ] Chốt số model (2) và model 2 (`qwen3.5:4b`, hoặc `gemma4:12b` nếu bản 4B không làm đúng định dạng hai stage).
- [ ] Chốt chế độ thinking cho model 2.
- [ ] Chạy thử model 2 trên P01 để kiểm tra định dạng.
- [ ] Ghi đủ cấu hình của GPT-6 cho các run Main.
