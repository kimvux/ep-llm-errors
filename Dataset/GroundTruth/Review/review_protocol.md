# Phiếu duyệt protocol và ký duyệt freeze

Cả nhóm cùng xem phiếu này trước khi freeze. Freeze khóa cả luật chấm, prompt và quy trình chạy, không chỉ ground truth. Cách điền: xem [Freeze/review_guide.md](../../Freeze/review_guide.md).

Protocol được duyệt: [protocol_v0.2.md](../../protocol_v0.2.md), SHA-256 lúc tạo phiếu `e9fa9e011ce2a6456c3169ad17397379a98ac2d3eca2eecb5cc4d239474740d7`.

## A. Các luật cần duyệt

| # | Nội dung | Quyết định | Ghi chú |
|---|---|---|---|
| P1 | Định nghĩa E1–E5 và bảng đơn vị chấm (mục Annotation). ([xem](../../protocol_v0.2.md#annotation)) | [Đồng ý / Không đồng ý] | |
| P2 | Luật `out_of_scope` cho input bị loại trừ (amendment 2026-11-26). ([xem](../../protocol_v0.2.md#annotation)) | [Đồng ý / Không đồng ý] | |
| P3 | Cách báo cáo P02 theo 17 feature (mục P02 feature denominators). ([xem](../../protocol_v0.2.md#p02-feature-denominators)) | [Đồng ý / Không đồng ý] | |
| P4 | Cách tính F(k), Q(k), mẫu số và NA (mục Frequencies and assessability). ([xem](../../protocol_v0.2.md#frequencies-and-assessability)) | [Đồng ý / Không đồng ý] | |
| P5 | Hai model, nội dung prompt (bỏ câu Source), Run ID và format check (amendment 2026-12-09). ([xem](../../protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure)) | [Đồng ý / Không đồng ý] | |
| P6 | Luật run hỏng: lỗi kỹ thuật, tối đa 3 lần thử, không gửi "continue". ([xem](../../protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure)) | [Đồng ý / Không đồng ý] | |
| P7 | Test `out_of_scope` vẫn tạo liên kết cho E3. ([xem](../../protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure)) | [Đồng ý / Không đồng ý] | |
| P8 | Chỉ chấm phiên bản bảng cuối cùng trong một câu trả lời. ([xem](../../protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure)) | [Đồng ý / Không đồng ý] | |
| P9 | Che tên model khi chấm và cổng freeze trước Main. ([xem](../../protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure)) | [Đồng ý / Không đồng ý] | |
| P10 | Độ mịn của P01: 3 obligation hành vi (n!, ValueError, TypeError) thay cho 7 lớp A1–A7. ([xem](../../GroundTruth/Pilot/P01.md)) | [Đồng ý / Không đồng ý] | |
| P11 | Cách đọc độ phủ của P02 theo 17 feature (chốt mà không chấm thử pilot). ([xem](../../GroundTruth/Pilot/P02.md)) | [Đồng ý / Không đồng ý] | |
| P12 | Không cho hai người chấm thử pilot trước freeze; ca chưa rõ khi chấm Main được phân xử và ghi log (quyết định 2026-12-09). ([xem](../../protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure)) | [Đồng ý / Không đồng ý] | |
| P13 | Ground truth không được tác giả review từng bài. Mỗi bài được một trợ lý AI review (trạng thái REVIEWED_BY_AI, hồ sơ ở Reports/ai_prereview); bài báo nêu rõ điều này là một hạn chế. ([xem](../../protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure)) | [Đồng ý / Không đồng ý] | |
| P14 | Nhóm đã đọc các điểm AI review nêu ra và ghi quyết định cho từng điểm. ([xem](../../Reports/ai_prereview/decisions.md)) | [Đồng ý / Không đồng ý] | |

## B. Bất đồng và cách xử lý

| Mục | Vấn đề | Nhóm quyết định | Thay đổi (commit hoặc "không đổi") |
|---|---|---|---|

## C. Ký duyệt

Mỗi thành viên ghi mã và ngày khi đã đồng ý với toàn bộ ground truth, protocol và kết quả review.

| Thành viên | Đồng ý freeze | Ngày |
|---|---|---|
| [mã] | [Có / Không] | [YYYY-MM-DD] |
