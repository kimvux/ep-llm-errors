# Hướng dẫn review ground truth

File này hướng dẫn điền phiếu review trong [GroundTruth/Review](../GroundTruth/Review/). Quy trình freeze chung nằm trong [README.md](README.md).

> Từ 2026-12-09 nhóm dùng đường AI review (bước 2 trong README) và không review riêng từng bài. Hướng dẫn này áp dụng khi một bài được tác giả review trên phiếu; bài đó khi xong sẽ có trạng thái REVIEWED_BY_HUMAN.

Review là bước các tác giả kiểm tra lại đáp án chuẩn (ground truth) trước khi khóa. Đáp án đã được đối chiếu tự động với thư viện thật (.NET, CPython, các grammar), nên phần cần người là **các lựa chọn phương pháp**: chia partition mịn đến đâu, input sai nhiều điều kiện thì xếp vào đâu, input nào nằm ngoài phạm vi. Review ghi lại rằng nhóm đã đọc và chấp nhận các lựa chọn đó trước khi thấy output của model.

## Quy tắc

1. **Review trong buổi họp nhóm** (khuyến nghị), mỗi buổi 5–6 bài. Có thể review cá nhân nếu không họp được; ghi rõ hình thức trong phiếu.
2. **Không xem output của Sonnet hay qwen** (`Result/Main/`, `Result/FormatCheck/`) trước khi review xong.
3. **Tự chia partition trước, ghi vào phiếu.** Mục "Bản nháp tự chia" phải là cách nhóm tự nghĩ ra từ contract, không chép từ bảng chuẩn hay từ AI.
4. **Được dùng AI để hỗ trợ, nhưng phải khai.** Ví dụ dịch câu hỏi tiếng Anh, giải thích một khái niệm. Quyết định Đồng ý hay Không đồng ý do người đưa ra. Ghi việc dùng AI vào dòng "Dùng AI" của phiếu; bài báo sẽ nêu điều này.
5. **Không sửa file ground truth trong lúc review.** Thấy sai thì ghi "Không đồng ý" kèm lý do. Việc sửa làm sau khi nhóm thống nhất (xem mục "Khi không đồng ý").

## Buổi họp review

Mỗi bài trong buổi họp làm theo thứ tự:

1. Một người đọc to contract trong `requirements.md`.
2. Cả nhóm cùng chia partition, một người ghi vào mục "Bản nháp tự chia" của phiếu. **Chưa mở bảng chuẩn.**
3. Mở `Rxx.md`, so bảng chuẩn với bản nháp. Chỗ nào khác nhau thì thảo luận: bản nháp thiếu, bảng chuẩn thiếu, hay chỉ là cách chia khác nhưng tương đương.
4. Mỗi người tính tay một vài fixture, nhất là các ca ở biên (mục B4).
5. Trả lời mục A và B, điền phần Thông tin.

Người soạn ground truth bài đó có thể ngồi trong buổi họp để giải thích, nhưng không trả lời thay nhóm. Ghi việc này ở dòng "Người soạn ground truth bài này có tham gia review".

## Chuẩn bị

Mỗi phiếu cần mở hai file, link nằm sẵn trong phiếu:

| File | Đọc gì |
|---|---|
| [requirements.md](../requirements.md) | Contract của bài: đoạn văn dưới tiêu đề `### Rxx` |
| `GroundTruth/Main/Rxx.md` (pilot: `GroundTruth/Pilot/Pxx.md`) | Bảng partition chuẩn, bảng fixture, mục Adjudication |

- Bảng *Representative and boundary cases* trong file `.md` có cùng nội dung với file `cases_*.json`, nên đọc bảng là đủ.
- Dòng `Status: Draft` ở đầu file `.md` là dòng cũ, bỏ qua. Trạng thái thật nằm trong các file `review_decisions*.md`.
- Thứ tự nên làm: Simple (R01–R05), rồi Medium (R06–R10), rồi Complex (R11–R15), cuối cùng là pilot (P01–P03). Bài Simple mất khoảng 20–30 phút, bài Complex có thể gần 1 tiếng.

## Các bước cho một phiếu

### Bước 1. Tự chia partition trước

Đọc contract và tự viết các nhóm input có cùng hành vi vào mục **Bản nháp tự chia** của phiếu, **trước khi** xem bảng chuẩn, mỗi dòng một partition. Làm vậy để bảng chuẩn không dẫn dắt mình; mục này cũng là bằng chứng nhóm đã tự suy nghĩ. Script freeze báo thiếu nếu mục này còn trống.

### Bước 2. So với bảng chuẩn (mục B1–B3)

Mở bảng *Reference partitions* trong `Rxx.md` và so với bản nháp.

| Mục | Kiểm tra | Cách làm |
|---|---|---|
| B1 | Mỗi dòng đều có căn cứ trong contract | Với mỗi dòng, chỉ ra được câu nào trong contract sinh ra nó |
| B2 | Không chồng lấn và phủ hết miền input | Nghĩ ra vài input bất kỳ, kể cả input "khó"; mỗi input phải rơi vào **đúng một** dòng |
| B3 | Hành vi mong đợi đúng | Cột *Required behavior* khớp với contract |

### Bước 3. Tính tay fixture (mục B4)

Chọn **ít nhất 5 fixture** trong bảng *Representative and boundary cases*, ưu tiên các ca nằm ở biên giữa hai partition. Với mỗi fixture, tự tính kết quả từ contract rồi so với cột *Expected*, và kiểm tra cột *Partition* có đúng không.

Ghi ID các fixture đã kiểm vào cột Ghi chú, ví dụ: `đã kiểm T02, T04, T07, T08, T12`.

### Bước 4. Input ngoài phạm vi (mục B5)

Các dòng có Partition là *Out of scope* là những input mà contract không định nghĩa hoặc loại trừ rõ. Kiểm tra hai điều:

- Các ca này đúng là nằm ngoài miền input của contract.
- Bảng chuẩn không biến chúng thành partition lỗi.

### Bước 5. Độ mịn (mục B6)

Câu hỏi ở đây là bảng chuẩn chia có hợp lý không:

- Có dòng nào gộp hai hành vi khác nhau, mà đáng lẽ phải tách?
- Có dòng nào tách ra mà hai bên cùng một hành vi và không có lý do?

Mục *Adjudication* trong `Rxx.md` giải thích vì sao chia như vậy. Đọc mục này trước khi kết luận.

### Bước 6. Câu hỏi riêng (mục A)

Đây là các câu hỏi lấy từ register, viết bằng tiếng Anh. Mỗi câu thường hỏi xác nhận một lựa chọn của người soạn. Một câu có thể gồm nhiều ý: đồng ý hết mới ghi "Đồng ý"; không đồng ý ý nào thì ghi ý đó và lý do.

Một số từ hay gặp:

| Từ | Nghĩa |
|---|---|
| obligation | một vùng trong bảng chuẩn mà model phải nhận ra; thiếu thì bị tính E1 |
| first-failure / precedence / priority | khi input sai nhiều điều kiện cùng lúc, nó được xếp vào partition của điều kiện được xét trước |
| refinement | model chia mịn hơn bảng chuẩn; vẫn được tính là đúng nếu từng phần đúng |
| union / merged region | model gộp nhiều vùng chuẩn thành một; vẫn được tính là đúng nếu hành vi giống nhau trên cả vùng |
| scope guard | fixture dùng để kiểm tra input ngoài phạm vi |
| inclusive / exclusive | có tính hay không tính điểm biên |

### Bước 7. Điền phần Thông tin

| Dòng | Điền |
|---|---|
| Hình thức | `họp nhóm` hoặc `cá nhân` |
| Người review | mã những người tham gia, ví dụ `M1, M2, M3` |
| Người soạn ground truth bài này có tham gia review | `Có` hoặc `Không` |
| Dùng AI | `Không`, hoặc `Có: ` kèm việc dùng, ví dụ `Có: dịch câu hỏi A1` |
| Ngày review | `YYYY-MM-DD` |
| Kết luận | `REVIEWED_BY_HUMAN` nếu đồng ý tất cả; `CẦN SỬA` nếu còn mục "Không đồng ý" |

Trong cột Quyết định chỉ ghi đúng `Đồng ý` hoặc `Không đồng ý`. Script đọc đúng hai cụm này, và báo lỗi nếu còn ô `[...]`.

### Bước 8. Lưu và đẩy lên

Lưu file phiếu, commit và push. Không sửa phần bảng "Tài liệu đã xem": hash ở đó do script ghi.

## Ví dụ: R02 (Integer clamp)

**Contract:** ba số nguyên 32-bit `v, lo, hi`. Nếu `lo > hi` thì báo lỗi `ArgumentException`. Ngược lại trả `lo` khi `v < lo`, trả `hi` khi `v > hi`, trả `v` khi `v` nằm trong đoạn (có tính hai đầu).

**Bước 1, bản nháp** (ghi vào phiếu):

```
- lo > hi: báo lỗi ArgumentException
- lo <= hi, v < lo: trả lo
- lo <= hi, lo <= v <= hi: trả v
- lo <= hi, v > hi: trả hi
```

**Bước 2:** bảng chuẩn có đúng 4 dòng R02-A đến R02-D. Thử input `(5, 3, 1)`: `lo > hi` nên chỉ thuộc R02-A, dù `v` lớn hơn cả hai biên. Câu "Reversed bounds take precedence" trong `R02.md` nói đúng điều này. Thử `(2, 0, 2)`: chỉ thuộc R02-C. B1, B2, B3 ghi Đồng ý.

**Bước 3:** tính tay:

| Fixture | Input | Tự tính | Bảng ghi |
|---|---|---|---|
| T02 | `[0, 2147483647, -2147483648]` | `lo > hi`, báo lỗi | ArgumentException, R02-A |
| T04 | `[-2147483648, -2147483647, -2147483647]` | `v < lo`, trả `lo` = -2147483647 | đúng, R02-B |
| T07 | `[2, 0, 2]` | `v = hi`, trong đoạn, trả 2 | đúng, R02-C |
| T08 | `[7, 7, 7]` | `lo = hi = v`, trả 7 | đúng, R02-C |
| T12 | `[2147483647, 2147483646, 2147483646]` | `v > hi`, trả 2147483646 | đúng, R02-D |

B4 ghi Đồng ý, ghi chú `đã kiểm T02, T04, T07, T08, T12`.

**Bước 4:** T13 là số vượt Int32, T14 là giá trị bool, T15 thiếu một đối số. Cả ba nằm ngoài miền "three signed 32-bit integers", và đều được ghi `out_of_scope`. B5 ghi Đồng ý.

**Bước 5:** có cần tách riêng `lo = hi` không? Khi `lo = hi = b` thì cả ba nhánh B, C, D đều trả `b`, nên không phải một hành vi mới. Mục Adjudication ghi rằng nếu model tách riêng ca này thì vẫn được tính đúng. B6 ghi Đồng ý.

**Bước 6:** câu A1 có ba ý:

- *Reversed-bound priority:* `lo > hi` luôn báo lỗi, bất kể `v`. Contract viết "If lo>hi, throw" trước rồi mới "Otherwise", nên đúng.
- *Endpoint assignment:* `v = lo` và `v = hi` được xếp vào C, vì contract ghi "inclusive range".
- *Equal bounds as refinement:* model tách riêng `lo = hi` vẫn được tính đúng, như bước 5.

A1 ghi Đồng ý.

**Bước 7:** ví dụ Hình thức `họp nhóm`, Người review `M1, M2, M3`, Dùng AI `Có: dịch câu hỏi A1`, Kết luận `REVIEWED_BY_HUMAN`.

## Khi không đồng ý

1. Ghi `Không đồng ý` và lý do cụ thể ở cột Ghi chú, ví dụ: "T09 phải thuộc R02-B vì …".
2. Kết luận ghi `CẦN SỬA`.
3. Nhóm họp, quyết định, rồi ghi vào mục **C** của phiếu, mỗi mục "Không đồng ý" một dòng:
   - *Nhóm quyết định*: giữ nguyên (kèm lý do) hoặc sửa.
   - *Thay đổi*: mã commit của lần sửa, hoặc `không đổi`.
4. Nếu sửa ground truth: người soạn sửa file, chạy lại `python Dataset/Freeze/run_checks.py --python "py -3.14" --pwsh pwsh --record`, và thêm một dòng vào decision log của register. Reviewer xem lại phần đã sửa, rồi chạy `python Dataset/Freeze/freeze.py rehash R02` (thay R02 bằng bài của mình) để ghi hash mới vào phiếu. `freeze.py check` cho biết file nào đã đổi.
5. Đổi Kết luận thành `REVIEWED_BY_HUMAN`.

Có mục "Không đồng ý" là bình thường. Một phiếu có vài mục không đồng ý kèm lý do rõ có giá trị hơn một phiếu đồng ý hết mà không kiểm kỹ.

## Sau khi đủ phiếu

Một người chạy:

```
python Dataset/Freeze/freeze.py mark-reviewed
python Dataset/Freeze/freeze.py check
```

`mark-reviewed` chuyển các bài có phiếu đầy đủ sang REVIEWED_BY_HUMAN. `check` liệt kê phiếu nào còn thiếu gì. Khi `check` báo `READY`, làm tiếp bước freeze trong [README.md](README.md).
