# Hướng dẫn chạy model

Quy tắc chung nằm trong [protocol v0.2, mục Amendment 2026-12-09](../protocol_v0.2.md) và cấu hình model nằm trong [model_setup.md](../model_setup.md). File này chỉ ghi các bước làm.

**Thứ tự:** chạy format check (P01–P03, mỗi model 1 lần) → freeze ground truth (tag `gt-freeze-*`) → chạy Main (R01–R15 × 3 lần cho mỗi model). Không chạy Main trước khi có tag freeze.

| Run | Run ID | File |
|---|---|---|
| Format check Sonnet | `P01-S-F` … `P03-S-F` | `Result/FormatCheck/sonnet/P01_Run01.md` |
| Format check qwen | `P01-Q-F` … `P03-Q-F` | `Result/FormatCheck/qwen/P01_Run01.md` |
| Main Sonnet | `R01-S-1` … `R15-S-3` | `Result/Main/sonnet/R01_Run01.md` … `R15_Run03.md` |
| Main qwen | `R01-Q-1` … `R15-Q-3` | `Result/Main/qwen/R01_Run01.md` … `R15_Run03.md` |

## Sonnet 5.5 trên claude.ai (chạy tay)

Các file Sonnet đã được tạo sẵn, có đủ prompt và contract. Mỗi người nhận một nhóm bài, ví dụ R01–R05, để không chạy trùng.

**Trước mỗi buổi:**

1. `git pull` để có file mới nhất. Trước run Main đầu tiên, kiểm tra đã có tag freeze: `git tag -l "gt-freeze-*"`.
2. Trong Settings của claude.ai: tắt web search, tắt memory (hoặc dùng chat ẩn danh). Để trống preferences cá nhân, style để mặc định. Thinking của Sonnet 5.5 không tắt được: để mặc định và ghi `Thinking: on` (kèm mức effort nếu thấy).

**Mỗi run:**

1. Mở file run, ví dụ `Result/Main/sonnet/R01_Run01.md`.
2. Mở một chat **mới** trên claude.ai, không nằm trong Project. Chọn Sonnet 5.5 ở ô chọn model.
3. Ghi giờ vào `Started at`.
4. Copy **toàn bộ** nội dung khung `Prompt 1` (phần giữa hai dòng ```` ``` ````, không lấy hai dòng đó) và gửi. Không thêm, bớt hay sửa chữ nào.
5. Chờ trả lời xong. Bấm nút copy dưới câu trả lời, dán vào chỗ `LLM Response 1`, thay cho dòng `[Dán nguyên văn …]`.
6. Copy khung `Prompt 2`, gửi trong **cùng cuộc chat**. Dán câu trả lời vào `LLM Response 2`.
7. Điền các dòng còn trong ngoặc vuông `[...]` ở đầu file và ở mục Notes: tên model đúng như ô chọn, Thinking, Web search, Memory, `Finished at`, `Status: ok`, `Run by` (mã người chạy, ví dụ M2).
8. Lưu file.

**Khi có sự cố:**

- Hết lượt sau Stage 1: chờ đến khi được gửi tiếp rồi gửi Stage 2 **trong cùng cuộc chat**. Ghi giờ gửi vào dòng `Stage 2 delayed by usage limit`. Run vẫn hợp lệ.
- Lỗi mạng, câu trả lời rỗng, câu trả lời dừng giữa chừng: **không** gõ "continue". Ghi `Status: failed: <lý do>` và sao file thành `R01_Run01_a1_failed.md` để giữ lại. Sau đó chạy lại trong chat mới, ghi `Attempt: 2`. Tối đa 3 lần.
- Model từ chối, không có bảng, thiếu test: đây **không** phải lỗi kỹ thuật. Giữ nguyên câu trả lời, ghi `Status: ok`, không chạy lại.
- Ô chọn model hiện tên khác Sonnet 5.5: ghi lại trong `Incidents` và báo nhóm. Run đó bị loại và chạy lại.

**Sau buổi chạy:** chạy `python Dataset/Runner/sync_run_log.py` để cập nhật `run_log.csv`, rồi commit và push. Không sửa `run_log.csv` bằng tay.

## qwen3.5:4b qua Ollama (chạy bằng script)

**Trước mỗi buổi:** mở ứng dụng Ollama. Script tự kiểm tra phiên bản Ollama (0.40.21) và digest của model (`d8b0f5e9760c`), sai thì dừng. Thinking tắt và `num_ctx` 16384 được gửi trong mỗi request, không phụ thuộc Settings của ứng dụng.

Chạy từ thư mục gốc của repo:

```
python Dataset/Runner/run_qwen.py formatcheck --dry-run
python Dataset/Runner/run_qwen.py formatcheck --run-by M1
python Dataset/Runner/run_qwen.py main --run-by M1
python Dataset/Runner/run_qwen.py main --req R01 R02 --runs 1 --run-by M1
```

- `--dry-run` chỉ in prompt ra màn hình, không gửi gì.
- `main` không có `--req` sẽ chạy cả 45 run; script bỏ qua run nào đã có file, nên chạy lại lệnh là chạy tiếp phần còn thiếu.
- Mỗi run lưu file `.md` và bản ghi API thô trong `raw/`. Run lỗi kỹ thuật tự chạy lại trong cuộc chat mới, tối đa 3 lần; mọi lần thử đều được giữ trong `raw/`.
- Cuối lệnh, script tự cập nhật `run_log.csv`. Sau đó commit và push.

Không sửa câu trả lời trong các file kết quả. Nếu cần ghi chú, ghi vào mục Notes.
