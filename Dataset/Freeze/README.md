# Hướng dẫn freeze ground truth

Freeze khóa ground truth, fixture, verifier, prompt và luật chấm trước khi chạy Main. Mỗi reference đi qua bốn trạng thái, ghi ở cột Status của các register `GroundTruth/review_decisions*.md`:

DRAFT → VERIFIED_BY_CODE → REVIEWED_BY_AI → FROZEN

Bài nào được tác giả review trên phiếu thì ở bước thứ ba có trạng thái REVIEWED_BY_HUMAN thay cho REVIEWED_BY_AI.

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

## Bước 2. REVIEWED_BY_AI (AI review, nhóm quyết các điểm mở)

Ngày 2026-12-09 nhóm chọn không review riêng từng bài (chờ duyệt ở mục P13 của phiếu protocol). Thay vào đó một trợ lý AI đã review cả 18 bài theo các bước của [review_guide.md](review_guide.md): tự chia partition trước khi mở bảng chuẩn, so với bảng chuẩn, tính lại mọi fixture trong phạm vi. Hồ sơ nằm trong [Reports/ai_prereview](../Reports/ai_prereview/README.md). **Đây không phải review của người**, và bài báo phải nêu điều này là một hạn chế (đã ghi trong protocol và bản thảo).

Việc nhóm cần làm:

1. Đọc mục "Điểm cần nhóm xem" trong [Reports/ai_prereview/README.md](../Reports/ai_prereview/README.md).
2. Ghi quyết định cho từng điểm trong [Reports/ai_prereview/decisions.md](../Reports/ai_prereview/decisions.md). Phần này do người điền.
3. Nếu có sửa ground truth: sửa, chạy lại `run_checks.py --record`, thêm một dòng vào decision log của register. Bài bị sửa phải được AI review lại, rồi cập nhật hash của bài đó trong `Reports/ai_prereview/reviewed_files.json`; cho tới lúc đó `freeze.py check` báo `changed`.
4. Ghi nhận:

```
python Dataset/Freeze/freeze.py mark-ai-reviewed
```

Lệnh chuyển các bài đang ở VERIFIED_BY_CODE, có hồ sơ AI review còn khớp hash, sang REVIEWED_BY_AI và ghi vào decision log rằng không có tác giả review riêng các bài này.

**Phiếu protocol:** cả nhóm cùng xem `review_protocol.md` (P1–P14). P13 duyệt việc dùng AI review thay cho review của tác giả, P14 xác nhận nhóm đã quyết các điểm ở bước 2. Nhóm đã quyết định không chấm thử pilot (mục P12); P10 và P11 chốt độ mịn P01 và cách đọc P02 mà không chấm thử. Mỗi thành viên đồng ý thì thêm một dòng ở mục C (Ký duyệt). Nếu protocol bị sửa sau khi tạo phiếu, script báo `changed` và nhóm phải duyệt lại.

### Đường khác: tác giả review một bài

Nếu nhóm muốn tự review một bài, điền phiếu `GroundTruth/Review/review_Rxx.md` theo [review_guide.md](review_guide.md) (bản nháp tự chia, người tham gia, việc dùng AI; không xem output của Sonnet hay qwen trước khi review xong), rồi chạy

```
python Dataset/Freeze/freeze.py mark-reviewed
```

Lệnh chuyển các bài có phiếu đủ và đang ở VERIFIED_BY_CODE sang REVIEWED_BY_HUMAN, và ghi tên reviewer vào decision log. Khi có bất đồng: nhóm quyết định rồi ghi vào mục C của phiếu; nếu phải sửa ground truth thì sửa, chạy lại `run_checks.py --record`, thêm một dòng vào decision log, xem lại phần đã sửa, rồi chạy `python Dataset/Freeze/freeze.py rehash Rxx`.

## Bước 3. FROZEN

Khi `freeze.py check` báo `READY to freeze R01-R15`:

```
python Dataset/Freeze/freeze.py freeze --tag gt-freeze-v1 --python "py -3.14" --pwsh pwsh
```

Lệnh chạy lại toàn bộ kiểm tra, chuyển các bài đã review (REVIEWED_BY_AI hoặc REVIEWED_BY_HUMAN) sang FROZEN, ghi trong FREEZE.md bài nào được review theo đường nào, và ghi [GroundTruth/FREEZE.md](../GroundTruth/FREEZE.md) với SHA-256 của mọi file bị khóa. Script không tự commit; nó in ra các lệnh git. Xem lại diff, rồi chạy các lệnh đó (commit, tạo tag, push cả tag).

Sau khi tag được push, `run_qwen.py main` mới chạy được, và người chạy Sonnet bắt đầu Main. Trước mỗi buổi chạy Main, `run_qwen.py` tự kiểm tra các file bị khóa bằng `freeze.py verify`.

## Sau freeze

- Không sửa file bị khóa một cách lặng lẽ. `python Dataset/Freeze/freeze.py verify` báo file nào đã đổi.
- Nếu buộc phải sửa: ghi decision log có ngày, sửa, review lại phần bị sửa, rồi freeze lại với tag mới: `freeze.py freeze --tag gt-freeze-v2 --supersede` (file cũ được giữ thành `FREEZE_gt-freeze-v1.md`). Ghi rõ run Main nào chạy trước hay sau lần sửa.
- Output của model, file chấm và ghi chú không bị khóa.
