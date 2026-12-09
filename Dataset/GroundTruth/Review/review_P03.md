# Phiếu review ground truth: P03 — Inventory update (complex)

Cách điền: xem [Freeze/README.md](../../Freeze/README.md). Thay mọi ô `[...]`. Mục nào "Không đồng ý" thì ghi lý do ở cột Ghi chú; sau khi nhóm thảo luận, ghi cách xử lý ở mục C.

## Thông tin

- Requirement: P03
- Reviewer: [mã reviewer, ví dụ M3]
- Không tham gia soạn ground truth này: [Có / Không]
- Ngày review: [YYYY-MM-DD]
- Kết luận: [REVIEWED_BY_HUMAN / CẦN SỬA]

## Tài liệu đã xem

Hash được ghi lúc tạo phiếu. Nếu file đổi sau đó, script freeze sẽ báo phải xem lại.

| File | SHA-256 |
|---|---|
| [requirements.md (mục P03)](../../requirements.md) | `ba812f6c0990a6ff0f067b650adb6de8d4893c585f3a764114c1f66632ec821b` |
| [GroundTruth/Pilot/P03.md](../../GroundTruth/Pilot/P03.md) | `478d52482b8b4dc3b160bfa1574b71cc34fe16f1cb8673c61ecf6db608af5ac5` |
| [GroundTruth/Pilot/cases_P01_P03.json](../../GroundTruth/Pilot/cases_P01_P03.json) | `681f5861e09ac14ac674a5bdfce94af8893c5b0f4cb5a25517bf923545c23671` |

## A. Câu hỏi riêng của bài này

| # | Câu hỏi (từ register) | Quyết định | Ghi chú |
|---|---|---|---|
| A1 | Confirm the bound-equality rule and that out-of-range inputs are labeled out of scope, not credited as negative classes. | [Đồng ý / Không đồng ý] | |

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
