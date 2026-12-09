# Hướng dẫn freeze ground truth

Freeze khóa ground truth, fixture, verifier, prompt và luật chấm trước khi chạy Main. Mỗi reference đi qua bốn trạng thái, ghi ở cột Status của các register `GroundTruth/review_decisions*.md`:

DRAFT → VERIFIED_BY_CODE → REVIEWED_BY_HUMAN → FROZEN

Xem trạng thái hiện tại và những gì còn thiếu (chạy từ thư mục gốc của repo):

```
python Dataset/Freeze/freeze.py check
```

## Bước 1. VERIFIED_BY_CODE (kiểm bằng code)

```
python Dataset/Freeze/run_checks.py --record
```

Lệnh chạy mọi verifier, bảng predicate, mutation test và selftest (khoảng 4 phút), ghi báo cáo `Reports/code_verification_<ngày>.md`, và chuyển các bài đạt sang VERIFIED_BY_CODE.

Ngày 2026-12-09 cả 18 bài đã qua bước này: lần chạy đầu trên Python 3.13.2 chuyển 12 bài, lần chạy thứ hai trên Python 3.14.10 với PowerShell 7.7.0 (.NET 11.0.0) chuyển nốt P01, R01–R03, R06, R07 ([báo cáo](../Reports/code_verification_2026-12-09_2.md)). Contract R01 và R02 trích tài liệu .NET 10, còn lần so sánh chạy trên .NET 11; kết quả vẫn khớp mọi fixture và probe. Reviewer của R01, R02 nên biết điểm này.

Nếu máy khác cần chạy lại: cài Python 3.14 và PowerShell 7, mở terminal mới rồi chạy

```
python Dataset/Freeze/run_checks.py --python "py -3.14" --pwsh pwsh --record
```

Không có PowerShell 7 thì R01 và R02 không qua được bước này. Không có Python 3.14 thì P01, R03, R06, R07 chỉ qua được khi nhóm quyết định chấp nhận khác biệt phiên bản (`--accept-runtime-difference`).

## Bước 2. REVIEWED_BY_HUMAN (người review độc lập)

Phiếu review nằm trong [GroundTruth/Review](../GroundTruth/Review/): mỗi bài một phiếu `review_Rxx.md`, cộng phiếu duyệt protocol `review_protocol.md`.

**Ai review:** người không tham gia soạn ground truth của bài đó. Nên có 2 reviewer chia nhau 18 bài. Reviewer không xem output của Sonnet hay qwen trước khi review xong.

**Mỗi phiếu:**

1. Mở contract trong `requirements.md`, bảng partition `GroundTruth/Main/Rxx.md` (pilot: `GroundTruth/Pilot/`) và file fixture `cases_*.json`. Các link nằm trong phiếu.
2. Trả lời từng dòng ở mục A (câu hỏi riêng lấy từ register) và mục B (kiểm tra chung): thay `[Đồng ý / Không đồng ý]` bằng một trong hai. Không đồng ý thì ghi lý do ở cột Ghi chú.
3. Điền phần Thông tin: mã reviewer, có tham gia soạn hay không, ngày, và Kết luận. Còn mục "Không đồng ý" chưa xử lý thì Kết luận là `CẦN SỬA`.
4. Commit phiếu.

**Khi có bất đồng:** nhóm họp, quyết định, rồi ghi vào mục C của phiếu (mỗi mục "Không đồng ý" một dòng). Nếu phải sửa ground truth: sửa, chạy lại `run_checks.py --record`, thêm một dòng vào decision log của register, và cập nhật hash trong phiếu (script báo `changed` khi file đã đổi sau khi tạo phiếu). Sau đó đổi Kết luận thành `REVIEWED_BY_HUMAN`.

**Ghi nhận:** khi phiếu đã đủ, chạy

```
python Dataset/Freeze/freeze.py mark-reviewed
```

Lệnh chuyển các bài có phiếu đủ và đang ở VERIFIED_BY_CODE sang REVIEWED_BY_HUMAN, và ghi tên reviewer vào decision log.

**Phiếu protocol:** cả nhóm cùng xem `review_protocol.md`. Nhóm đã quyết định không chấm thử pilot (mục P12); P10 và P11 chốt độ mịn P01 và cách đọc P02 mà không chấm thử. Mỗi thành viên đồng ý thì thêm một dòng ở mục C (Ký duyệt). Nếu protocol bị sửa sau khi tạo phiếu, script báo `changed` và nhóm phải duyệt lại.

## Bước 3. FROZEN

Khi `freeze.py check` báo `READY to freeze R01-R15`:

```
python Dataset/Freeze/freeze.py freeze --tag gt-freeze-v1 --python "py -3.14" --pwsh pwsh
```

Lệnh chạy lại toàn bộ kiểm tra, chuyển các bài đã review sang FROZEN, và ghi [GroundTruth/FREEZE.md](../GroundTruth/FREEZE.md) với SHA-256 của mọi file bị khóa. Script không tự commit; nó in ra các lệnh git. Xem lại diff, rồi chạy các lệnh đó (commit, tạo tag, push cả tag).

Sau khi tag được push, `run_qwen.py main` mới chạy được, và người chạy Sonnet bắt đầu Main. Trước mỗi buổi chạy Main, `run_qwen.py` tự kiểm tra các file bị khóa bằng `freeze.py verify`.

## Sau freeze

- Không sửa file bị khóa một cách lặng lẽ. `python Dataset/Freeze/freeze.py verify` báo file nào đã đổi.
- Nếu buộc phải sửa: ghi decision log có ngày, sửa, review lại phần bị sửa, rồi freeze lại với tag mới: `freeze.py freeze --tag gt-freeze-v2 --supersede` (file cũ được giữ thành `FREEZE_gt-freeze-v1.md`). Ghi rõ run Main nào chạy trước hay sau lần sửa.
- Output của model, file chấm và ghi chú không bị khóa.
