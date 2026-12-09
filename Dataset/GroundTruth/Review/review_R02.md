# Phiếu review ground truth: R02 — Integer clamp

Cách điền: xem [Freeze/README.md](../../Freeze/README.md). Thay mọi ô `[...]`. Mục nào "Không đồng ý" thì ghi lý do ở cột Ghi chú; sau khi nhóm thảo luận, ghi cách xử lý ở mục C.

## Thông tin

- Requirement: R02
- Reviewer: [mã reviewer, ví dụ M3]
- Không tham gia soạn ground truth này: [Có / Không]
- Ngày review: [YYYY-MM-DD]
- Kết luận: [REVIEWED_BY_HUMAN / CẦN SỬA]

## Tài liệu đã xem

Hash được ghi lúc tạo phiếu. Nếu file đổi sau đó, script freeze sẽ báo phải xem lại.

| File | SHA-256 |
|---|---|
| [requirements.md (mục R02)](../../requirements.md) | `ba812f6c0990a6ff0f067b650adb6de8d4893c585f3a764114c1f66632ec821b` |
| [GroundTruth/Main/R02.md](../../GroundTruth/Main/R02.md) | `a6e7ac4d992bc5258c73e5b5c91179fdb3592bf4811fd67f70e1871c1c652072` |
| [GroundTruth/Main/cases_R01_R05.json](../../GroundTruth/Main/cases_R01_R05.json) | `8536fbd39cbe0c54c14248f9d89c455ac8783d13b833778bd9b35359612491b8` |

## A. Câu hỏi riêng của bài này

| # | Câu hỏi (từ register) | Quyết định | Ghi chú |
|---|---|---|---|
| A1 | Confirm reversed-bound priority, endpoint assignment, and that equal bounds are eligible as a refinement covering portions of the ordered-bound regions. | [Đồng ý / Không đồng ý] | |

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
