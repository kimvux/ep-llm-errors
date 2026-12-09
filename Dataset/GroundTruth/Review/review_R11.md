# Phiếu review ground truth: R11 — Recurrence rule validation (restricted profile)

Cách điền: xem [Freeze/review_guide.md](../../Freeze/review_guide.md). Thay mọi ô `[...]`. Mục nào "Không đồng ý" thì ghi lý do ở cột Ghi chú; sau khi nhóm thảo luận, ghi cách xử lý ở mục C.

## Thông tin

- Requirement: R11
- Hình thức: [họp nhóm / cá nhân]
- Người review: [mã những người tham gia, ví dụ M1, M2, M3]
- Người soạn ground truth bài này có tham gia review: [Có / Không]
- Dùng AI: [Không / Có: dùng để làm gì, ví dụ dịch câu hỏi]
- Ngày review: [YYYY-MM-DD]
- Kết luận: [REVIEWED_BY_HUMAN / CẦN SỬA]

## Bản nháp tự chia

Ghi các partition nhóm tự chia từ contract **trước khi** xem bảng chuẩn, mỗi dòng một partition (điều kiện và hành vi). Không chép từ bảng chuẩn hay từ AI.

[điền ở đây]

## Tài liệu đã xem

Hash được ghi lúc tạo phiếu. Nếu file đổi sau đó, script freeze sẽ báo phải xem lại.

| File | SHA-256 |
|---|---|
| [requirements.md (mục R11)](../../requirements.md) | `ba812f6c0990a6ff0f067b650adb6de8d4893c585f3a764114c1f66632ec821b` |
| [GroundTruth/Main/R11.md](../../GroundTruth/Main/R11.md) | `f5dabd196624d73f6e09b0b58a0282de00beda5945569397b48d562b79c5ecda` |
| [GroundTruth/Main/cases_R11_R15.json](../../GroundTruth/Main/cases_R11_R15.json) | `680e51e2d5af510953024b39deea1989f6f7ca0e405feeab95bdbd8a4ed7b0cb` |

## A. Câu hỏi riêng của bài này

| # | Câu hỏi (từ register) | Quyết định | Ghi chú |
|---|---|---|---|
| A1 | Unknown keys, leading zeros in COUNT/INTERVAL, UNTIL year 0001–9999 and case-sensitive uppercase are now stated in contract v0.2. | [Đồng ý / Không đồng ý] | |
| A2 | Confirm canonical spelling for list elements and the first-failure assignment for multiple defects. | [Đồng ý / Không đồng ý] | |

## B. Kiểm tra chung

| # | Nội dung | Quyết định | Ghi chú |
|---|---|---|---|
| B1 | Bảng partition chỉ dùng điều kiện có trong contract; không thêm hành vi mà contract không nói. | [Đồng ý / Không đồng ý] | |
| B2 | Các vùng không chồng lấn (mỗi input thuộc đúng một partition chuẩn) và cùng nhau phủ hết miền input. | [Đồng ý / Không đồng ý] | |
| B3 | Kết quả mong đợi (expected) của từng partition đúng theo contract. | [Đồng ý / Không đồng ý] | |
| B4 | Đã xem ít nhất 5 fixture, trong đó có fixture nằm ở biên giữa hai partition; input và expected đều đúng. | [Đồng ý / Không đồng ý] | |
| B5 | Input bị contract loại trừ hoặc nằm ngoài phạm vi được xử lý đúng (scope guard, `out_of_scope`). | [Đồng ý / Không đồng ý] | |
| B6 | Độ mịn của các obligation dùng để tính E1 hợp lý: không gộp hai hành vi khác nhau, không tách vô cớ. | [Đồng ý / Không đồng ý] | |

## C. Bất đồng và cách xử lý

Điền sau khi nhóm thảo luận. Mỗi mục "Không đồng ý" ở A hoặc B cần một dòng.

| Mục | Vấn đề | Nhóm quyết định | Thay đổi (commit hoặc "không đổi") |
|---|---|---|---|
