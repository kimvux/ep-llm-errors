# Quyết định của nhóm về các điểm AI review nêu ra

AI review ([README.md](README.md), mục "Điểm cần nhóm xem") nêu 9 điểm là lựa chọn diễn giải hoặc chỗ thiếu fixture. Nhóm quyết định từng điểm ở đây trước khi freeze; `freeze.py check` báo thiếu nếu còn ô `[...]`. Trợ lý AI không tự quyết các điểm này. Cột quyết định bên dưới được chép theo quyết định của nhóm gửi ngày 2026-12-09 (giữ nguyên cả 9 điểm); người quyết định tự điền mã của mình.

- Người quyết định: [mã những người tham gia, ví dụ M1, M2, M3]
- Ngày: 2026-12-09

Nếu quyết định là sửa ground truth: sửa, chạy lại `run_checks.py --record`, thêm một dòng vào decision log của register. Bài bị sửa phải được AI review lại, rồi mới cập nhật hash của bài đó trong [reviewed_files.json](reviewed_files.json) (`freeze.py check` báo `changed` cho tới lúc đó).

## Quyết định

| # | Bài | Điểm | Nhóm quyết định | Thay đổi (commit hoặc "không đổi") |
|---|---|---|---|---|
| 1 | R14 | Scope guard bỏ qua space/tab đầu chuỗi và hoa thường (`" bytes=0-1"` thành `out_of_scope`); đọc sát contract thì là `Invalid`. | giữ nguyên (nhóm chấp nhận diễn giải hiện tại) | không đổi |
| 2 | R07 | `[2001:db8::]/32` được coi là IPv6 bị loại (`out_of_scope`); đọc sát contract thì là R07-B, `Invalid`. | giữ nguyên (nhóm chấp nhận diễn giải hiện tại) | không đổi |
| 3 | R11 | Luật "nonempty" được áp cho cả BYMONTHDAY và BYDAY; chưa có fixture danh sách rỗng. | giữ nguyên (nhóm chấp nhận diễn giải hiện tại) | không đổi |
| 4 | R11 | UNTIL tách sai dạng (I) và sai lịch/giờ (J); COUNT, INTERVAL và các danh sách thì gộp. | giữ nguyên (nhóm chấp nhận diễn giải hiện tại) | không đổi |
| 5 | P01, P03, R06, R14 | Độ mịn giữa các bài: P01 gộp theo hành vi; P03, R14 giữ dòng chạm biên; R06 tách Valid nhưng gộp `day > L`. | giữ nguyên (nhóm chấp nhận diễn giải hiện tại) | không đổi |
| 6 | R13 | Không có fixture PUT cho R13-A và R13-B. | giữ nguyên (nhóm chấp nhận diễn giải hiện tại) | không đổi |
| 7 | R11 | Không có fixture cho giá trị FREQ viết thường, weekday viết thường, `t` thường trong UNTIL. | giữ nguyên (nhóm chấp nhận diễn giải hiện tại) | không đổi |
| 8 | R05 | `"00"` xếp vào C (số 0 đứng đầu) thay vì F (còn thừa ký tự). | giữ nguyên (nhóm chấp nhận diễn giải hiện tại) | không đổi |
| 9 | R04, R07 | Thành phần rỗng: lỗi hình dạng ở R04, lỗi cách viết ở R07. | giữ nguyên (nhóm chấp nhận diễn giải hiện tại) | không đổi |
