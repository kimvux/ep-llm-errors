# Ý tưởng bài báo

**Tên làm việc:** *An Empirical Analysis of Equivalence Partitioning Errors in LLM-Based Test Case Generation*
**Cập nhật:** 2026-12-09

## Mục tiêu

Đo xem khi LLM sinh test case theo phương pháp phân hoạch tương đương (Equivalence Partitioning, EP) thì nó **sai ở đâu và sai thường xuyên đến mức nào**. Bài không dừng ở câu "đúng bao nhiêu %", mà tách lỗi thành 5 loại:

| Mã | Lỗi | Bước bị chấm |
|---|---|---|
| E1 | Thiếu partition (obligation chuẩn không được phủ đủ) | Stage 1 |
| E2 | Partition xác định sai | Stage 1 |
| E3 | Partition đúng nhưng không có test | Stage 2 |
| E4 | Input của test sai | Stage 2 |
| E5 | Expected result sai | Stage 2 |

Câu hỏi nghiên cứu:

- **RQ1:** mỗi loại lỗi xuất hiện trong bao nhiêu % run?
- **RQ2:** bao nhiêu unit bị ảnh hưởng trong mỗi loại lỗi?
- **RQ3:** loại lỗi nào hay đi cùng nhau trong một run?

## Cách thực hiện

1. **Dataset:** 18 requirement viết lại từ API và chuẩn thật (.NET, Python, các RFC, SemVer, JSON Schema…). Gồm 3 bài pilot (P01–P03) và 15 bài Main (R01–R15), chia ba mức Simple, Medium, Complex.
2. **Ground truth:** mỗi bài có bảng partition chuẩn, fixture và oracle chạy được. Ground truth được kiểm bằng oracle độc lập, mutation testing, kiểm tra bảng predicate, rồi một trợ lý AI review từng bài (không có tác giả review riêng từng bài; đây là hạn chế phải nêu trong bài báo), sau đó mới freeze (khóa phiên bản và hash).
3. **Chạy model:** mỗi bài chạy 3 lần, mỗi lần một cuộc chat mới gồm 2 bước. Stage 1 xác định partition, Stage 2 sinh test cho từng partition. Mỗi model 45 run Main, hai model là 90 run.
4. **Chấm điểm:** hai người chấm độc lập theo rubric E1–E5. Stage 1 được chấm cho E1/E2, Stage 2 cho E3–E5. Partition mà model tách mịn hơn chuẩn vẫn được tính là đúng. Script tính các chỉ số: tần suất lỗi theo run F(k), tỉ lệ unit lỗi Q(k), đồng xuất hiện lỗi, độ phủ, và khoảng tin cậy bằng cluster bootstrap.

## Kết quả sẽ cho

- Bảng tần suất từng loại lỗi theo run và theo unit, tách theo độ phức tạp của bài. Từ đó biết LLM yếu ở **bước nhận diện partition** hay ở **bước viết test**.
- Các cặp lỗi hay đi cùng nhau.
- Một **taxonomy kèm quy trình chấm** có thể dùng lại cho các nghiên cứu khác. Đây là đóng góp về phương pháp, có giá trị dù kết quả thực nghiệm ra thế nào.

## Hiện trạng

- **Xong ở mức Draft:** phần phương pháp và công cụ.
  - Ground truth của 18 bài, kèm oracle và verifier.
  - Mutation testing và kiểm tra bảng predicate cho 15 bài Main.
  - Định dạng annotation và script tính metric ([Dataset/Evaluation](Dataset/Evaluation/README.md)).
  - Bài báo ([Equivalence_Partitioning_Errors_IEEE_Revised_v2.docx](Equivalence_Partitioning_Errors_IEEE_Revised_v2.docx)): khối tác giả, Abstract, Related Work, Methodology (có đoạn phân định EP với BVA), mục V. Threats to Validity và 8 tài liệu tham khảo.
- **Góp ý của cô (2026-12-07):**
  - Đã sửa: phân định EP với BVA, và giới hạn tổng quát hóa (mục Threats to Validity).
  - Nhóm đã chốt (2026-12-09): nộp **bài hoàn chỉnh** (không phải registered report), dùng **2 model** là Claude Sonnet 5.5 (claude.ai gói Free, chạy tay) và `qwen3.5:4b` (chạy local bằng Ollama qua script), thinking tắt ở cả hai. Cấu hình ghi ở [Dataset/model_setup.md](Dataset/model_setup.md).
  - Không dùng ChatGPT cho Main vì gói miễn phí không cho biết model đang trả lời, còn API hay Plus thì không có kinh phí. Tên "GPT-6" trong 9 run pilot chưa được xác minh.
- **Không chấm thử pilot bằng người (nhóm quyết định 2026-12-09);** hạn chế này đã ghi trong protocol và mục Threats to Validity.
- **Pilot đã có bản chấm nháp (do AI chấm, chưa độc lập):** 9 run, 188 partition, 188 test, không lỗi E1–E5 theo cách đọc feature ([báo cáo](Dataset/Reports/pilot_readjudication_v0.2.md)).
- **Chưa có kết quả Main:** 90 run Main (45 run cho mỗi model) chưa chạy.
- **Còn phải làm:**
  1. Nhóm đọc [AI review](Dataset/Reports/ai_prereview/README.md) của 18 bài, ghi quyết định cho 9 điểm nó nêu ra ([decisions.md](Dataset/Reports/ai_prereview/decisions.md)), duyệt và ký phiếu protocol, rồi freeze (các bước ở [Dataset/Freeze](Dataset/Freeze/README.md)). Tác giả không review riêng từng bài; cả 18 bài đã qua bước kiểm bằng code ngày 2026-12-09.
  2. Chạy format check Sonnet P01–P03 (qwen đã xong; bộ công cụ chạy và hướng dẫn ở [Dataset/Runner](Dataset/Runner/README.md)).
  3. Chạy 90 run Main (45 run cho mỗi model), chỉ sau khi có tag freeze.
  4. Hai người chấm độc lập trên bản đã che tên model rồi phân xử ([hướng dẫn chấm](Dataset/Evaluation/annotation_guide.md), script `Dataset/Evaluation/blind.py`).
  5. Viết Results, Discussion và Conclusion.
