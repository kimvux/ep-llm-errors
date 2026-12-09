# AI pre-review của ground truth (2026-12-09)

**Đây không phải review của tác giả.** File này do một trợ lý AI (Claude, model `claude-fable-5-2`) viết theo yêu cầu của một thành viên nhóm, làm theo các bước trong [Freeze/review_guide.md](../../Freeze/review_guide.md). Không có quyết định "Đồng ý / Không đồng ý" nào ở đây được tính là quyết định của nhóm.

**Cập nhật cùng ngày:** nhóm chọn không review riêng từng bài. File này là hồ sơ của bước REVIEWED_BY_AI ([Freeze/README.md](../../Freeze/README.md), bước 2). Bài nào chỉ qua bước này thì chưa được người review, và protocol cùng bài báo ghi rõ như vậy. Quyết định của nhóm về 9 điểm bên dưới nằm trong [decisions.md](decisions.md); hash của các file đã xem nằm trong [reviewed_files.json](reviewed_files.json).

- Không sửa phiếu nào trong [GroundTruth/Review](../../GroundTruth/Review/), không sửa ground truth, fixture, register hay protocol. `freeze.py check` cho kết quả như trước: 18 bài `VERIFIED_BY_CODE`, phiếu `incomplete`.
- Không mở `Result/Main/` hay `Result/FormatCheck/` (quy tắc 2 của guide).
- Xem trên commit `9d082c9` của nhánh `main`.
- Phiếu protocol (`review_protocol.md`, mục P1–P13 và phần ký duyệt) **không** nằm trong phạm vi: đó là lựa chọn phương pháp và chữ ký của nhóm.

## Cách dùng để không vi phạm guide

1. **Chưa ghi "Bản nháp tự chia" của bài nào thì chưa đọc phần của bài đó ở dưới.** Mỗi phần có bản nháp của AI và nội dung bảng chuẩn; đọc trước là trái quy tắc 3.
2. Sau khi nhóm đã tự chia và so với bảng chuẩn, có thể dùng mục "Điểm cần nhóm xem" làm danh sách câu hỏi thêm. Quyết định vẫn do người đưa ra.
3. Nếu có dùng file này, ghi ở dòng "Dùng AI" của phiếu, ví dụ: `Có: đọc AI pre-review (Reports/ai_prereview) sau khi tự chia`.

## Cách AI làm

| Bước của guide | AI đã làm gì |
|---|---|
| 1. Tự chia | Đọc `requirements.md`, viết bản nháp cho cả 18 bài **trước khi** mở bất kỳ file `Rxx.md`/`Pxx.md` nào. Bản nháp được chép nguyên vào từng phần bên dưới, kể cả chỗ thô hơn bảng chuẩn. |
| 2. So bảng chuẩn (B1–B3) | So từng dòng với contract; thử input có nhiều lỗi cùng lúc để kiểm "đúng một dòng". |
| 3. Fixture (B4) | Dò tay cột Partition và Expected của mọi fixture trong phạm vi. Ngoài ra viết lại 18 hàm từ contract trong [recheck_fixtures.py](recheck_fixtures.py) (không import oracle của dự án) và chạy trên các file `cases_*.json`. |
| 4. Ngoài phạm vi (B5) | Đối chiếu từng dòng *Out of scope* với câu loại trừ trong contract. |
| 5. Độ mịn (B6) | Đọc mục Adjudication, so độ mịn giữa các bài. |
| 6. Câu hỏi riêng (A) | Nêu ý kiến cho từng câu, tách từng ý. |

Kết quả chạy lại fixture (Python 3.10.12): **421/421 fixture trong phạm vi khớp**, 67 fixture `out_of_scope` bỏ qua, và 488/488 dòng bảng trong file `.md` trùng với JSON (ID, partition, input, expected).

| Bài | Fixture | Trong phạm vi | Tính lại khớp | Out of scope | Bài | Fixture | Trong phạm vi | Tính lại khớp | Out of scope |
|---|---|---|---|---|---|---|---|---|---|
| R01 | 13 | 11 | 11 | 2 | R10 | 27 | 21 | 21 | 6 |
| R02 | 15 | 12 | 12 | 3 | R11 | 55 | 52 | 52 | 3 |
| R03 | 13 | 9 | 9 | 4 | R12 | 25 | 18 | 18 | 7 |
| R04 | 21 | 19 | 19 | 2 | R13 | 26 | 19 | 19 | 7 |
| R05 | 37 | 35 | 35 | 2 | R14 | 31 | 25 | 25 | 6 |
| R06 | 32 | 29 | 29 | 3 | R15 | 28 | 28 | 28 | 0 |
| R07 | 38 | 32 | 32 | 6 | P01 | 17 | 14 | 14 | 3 |
| R08 | 23 | 23 | 23 | 0 | P02 | 31 | 25 | 25 | 6 |
| R09 | 24 | 21 | 21 | 3 | P03 | 32 | 28 | 28 | 4 |

Giới hạn: script chỉ kiểm cột Expected, còn cột Partition là do AI dò tay. AI cũng có thể đọc contract theo cùng một hướng với người soạn (ground truth vốn được soạn có AI hỗ trợ), nên việc AI "không thấy vấn đề" là bằng chứng yếu hơn việc nhóm tự kiểm.

## Tóm tắt

AI không tìm thấy fixture nào có Expected hay Partition sai, và không tìm thấy bảng chuẩn nào chồng lấn hoặc hở miền input. Không có mục A hay B nào mà AI sẽ đề nghị "Không đồng ý". Có 9 điểm là lựa chọn diễn giải hoặc chỗ thiếu fixture mà nhóm nên chủ động quyết, vì chúng ảnh hưởng tới mẫu số E1 hoặc nhãn `out_of_scope`.

## Điểm cần nhóm xem

Xếp theo mức ảnh hưởng tới việc chấm.

1. **R14, scope guard rộng hơn câu chữ contract.** Contract loại candidate "beginning with a `bytes=` unit prefix or a `Range:` header name". `R14.md` (mục Domain) cho guard bỏ qua space/tab đầu chuỗi và không phân biệt hoa thường, nên `" bytes=0-1"` hay `"BYTES=0-1"` thành `out_of_scope`. Đọc sát contract thì hai chuỗi này là candidate sai cú pháp, tức `Invalid` (R14-A). Không có fixture nào cho hai dạng này. Nếu model sinh test kiểu đó, nhãn sẽ khác nhau tùy cách đọc.
2. **R07, IPv6 trong ngoặc vuông.** Contract loại "IPv6 addresses with or without a prefix". `R07.md` coi cả `[2001:db8::]/32` (T30) là IPv6 bị loại. Dạng có ngoặc là cú pháp của URI, không phải địa chỉ IPv6 thuần; đọc sát thì nó là chuỗi sai dạng, tức R07-B. Kết quả `Invalid` hay `out_of_scope` phụ thuộc lựa chọn này.
3. **R11, danh sách rỗng.** Contract chỉ ghi "nonempty" cho BYMONTH. `R11.md` áp cùng luật cho BYMONTHDAY và BYDAY (giá trị `""` là phần tử rỗng, sai dạng). Hợp lý, nhưng là diễn giải, và không có fixture nào có giá trị danh sách rỗng.
4. **R11, độ mịn không đều.** UNTIL tách thành sai dạng (I) và sai lịch/giờ (J), còn COUNT, INTERVAL và ba danh sách thì gộp "sai dạng" với "ngoài khoảng" vào một obligation (G, H, K, L, N). Cả hai cách đều bám contract; nhóm nên xác nhận là cố ý (câu B6).
5. **Độ mịn giữa các bài.** P01 đã gộp về 3 obligation theo hành vi, coi biên là fixture. P03 vẫn giữ dòng bão hòa riêng (C01/C02, C05/C06, …), R14 giữ dòng cắt ở biên riêng (F/G, I/J), R06 tách phía Valid theo độ dài tháng (D–G) nhưng phía `day > L` chỉ có một dòng H. Mục Adjudication của từng bài đều cho phép một công thức `clamp`/`min` đúng phủ cả cặp, nên điểm số ít bị ảnh hưởng, nhưng mẫu số E1 thì có. Liên quan mục P10 của phiếu protocol.
6. **R13, thiếu fixture PUT cho A và B.** Ba fixture PUT hiện có là T09 (D), T16 và T17 (F). Không có ca PUT nào trượt If-Match hoặc If-Unmodified-Since (412). Hành vi theo contract là rõ; đây chỉ là chỗ fixture mỏng.
7. **R11, thiếu fixture cho ba luật hoa thường.** Có `freq` (khóa, T08) và `z` (T20), nhưng không có giá trị FREQ viết thường (`daily`), weekday viết thường (`mo`), hay `t` thường trong UNTIL. Hàm viết lại của AI trả `Invalid` cho cả ba, đúng với contract.
8. **R05, ranh giới C và F.** `"00"` có thể đọc là "số 0 rồi còn thừa ký tự" (F) thay vì "số 0 đứng đầu" (C). `R05.md` chọn C bằng thứ tự scan. Lựa chọn rõ ràng và có ghi, chỉ cần nhóm biết khi trả lời A1.
9. **R07 so với R04, thành phần rỗng.** Ở R04 thành phần rỗng (`1..3`) thuộc lỗi hình dạng (B). Ở R07 octet rỗng (`192..2.0/24`, T12) thuộc lỗi cách viết (C), không phải hình dạng (B). Mỗi bài nhất quán trong nội bộ; chỉ khác quy ước.

Ghi chú không ảnh hưởng tới chấm (không cần sửa trước freeze; sửa sẽ làm đổi hash trong phiếu):

- Đầu file R01–R05 ghi "requirements.md v0.1" và `cases_R01_R05.json` ghi `"contract_version": "0.1"` trong khi `requirements.md` là v0.2. Register (dòng 0.2) đã giải thích: văn bản R01–R05 không đổi.
- Cột "Automated evidence" của R03 trong `review_decisions.md` còn ghi CPython 3.13.2, và dòng R06, R07 trong `review_decisions_R06_R10.md` còn ghi "Repeat on CPython 3.14 or document acceptance of 3.13.2". Decision log 0.4 đã ghi cả ba chạy trên 3.14.10. Câu hỏi A trong phiếu R03, R06, R07 đã bỏ phần này.
- Đoạn mở đầu của ba register Main còn ghi các reference vẫn là Draft; trạng thái thật là `VERIFIED_BY_CODE` và quy trình đã đổi sang tác giả review (log 0.5).
- R01, R02: contract trích .NET 10, lần so chạy trên .NET 11 (đã nêu trong `Freeze/README.md`).

---

## R01 — Whitespace predicate

**Bản nháp của AI:**

```
- null: true
- chuỗi rỗng: true
- chuỗi khác rỗng, mọi ký tự là whitespace (space, tab, LF, VT, FF, CR, U+2000): true
- chuỗi có ít nhất một ký tự không phải whitespace (kể cả U+200B): false
```

**So với bảng chuẩn:** trùng 4 dòng A–D.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | Contract liệt kê ba trường hợp true riêng ("null, empty, or composed solely of whitespace"), nên 4 obligation có căn cứ. Một luật gộp đúng phủ A–C là hợp lý. |
| A2 | Không thấy vấn đề | T07 `" ​ \t"` có U+200B nên thuộc D, false. |
| B1–B3 | Không thấy vấn đề | Thử `"\t​"` (D), `" "` (C), `""` (B): mỗi input đúng một dòng. |
| B4 | Không thấy vấn đề | Đã kiểm T01–T11. T09 (NUL), T10 (U+001C), T11 (DEL) đều không thuộc tập whitespace của contract, false. |
| B5 | Không thấy vấn đề | T12 (U+00A0) và T13 (số) nằm ngoài "null or a string over ASCII plus U+2000 and U+200B". |
| B6 | Không thấy vấn đề | |

## R02 — Integer clamp

**Bản nháp của AI:**

```
- lo > hi: ArgumentException (bất kể v)
- lo <= hi, v < lo: trả lo
- lo <= hi, lo <= v <= hi: trả v
- lo <= hi, v > hi: trả hi
```

**So với bảng chuẩn:** trùng 4 dòng. (Guide dùng chính bài này làm ví dụ, nên bản nháp này không độc lập với guide.)

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | Cả ba ý: "If lo>hi, throw" đứng trước "Otherwise"; "inclusive range" đặt hai đầu vào C; `lo = hi` cho cùng kết quả ở B, C, D. |
| B1–B3 | Không thấy vấn đề | Thử `(5,3,1)` (A), `(2,0,2)` (C), `(7,7,7)` (C). |
| B4 | Không thấy vấn đề | Đã kiểm T01–T12, gồm các ca ở biên Int32 T02, T04, T09, T10, T12. |
| B5 | Không thấy vấn đề | T13 vượt Int32, T14 bool, T15 thiếu đối số. |
| B6 | Không thấy vấn đề | |

## R03 — Median

**Bản nháp của AI:**

```
- danh sách rỗng: StatisticsError
- độ dài lẻ: phần tử giữa sau khi sắp xếp
- độ dài chẵn: trung bình cộng hai phần tử giữa
```

**So với bảng chuẩn:** trùng 3 dòng.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | Loại bool là lựa chọn của nghiên cứu (trong Python `bool` là lớp con của `int`), hợp với "list of integers". So theo giá trị là câu chữ của contract. |
| B1–B3 | Không thấy vấn đề | |
| B4 | Không thấy vấn đề | Đã kiểm T01–T09. T04 `[0,0,-4]` → 0; T05 `[4,-3]` → 0.5; T08 → 999999.5; T09 `[-4,20,-4,0]` → -2. |
| B5 | Không thấy vấn đề | T10 vượt 1000000, T11 số thực, T12 bool, T13 null. |
| B6 | Không thấy vấn đề | |

## R04 — Version core

**Bản nháp của AI:**

```
- đúng 3 thành phần, mỗi thành phần là 0 hoặc bắt đầu bằng 1-9 rồi chỉ có chữ số: chấp nhận
- chuỗi rỗng: từ chối
- số thành phần khác 3 (ít hơn hoặc nhiều hơn): từ chối
- có thành phần rỗng (1..3, .2.3, 1.2.): từ chối
- có ký tự không phải chữ số (tiền tố v, hậu tố -alpha, +build, dấu, khoảng trắng): từ chối
- thành phần dài hơn 1 ký tự và bắt đầu bằng 0: từ chối
```

**So với bảng chuẩn:** bản nháp mịn hơn. Ba dòng "rỗng", "sai số thành phần", "thành phần rỗng" của AI đều nằm trong R04-B; hai dòng còn lại là C và D.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | Thứ tự hình dạng → ký tự → số 0 đứng đầu chỉ để gán ID. T19 `"01.2.x"` vào C vì lỗi ký tự được xét trước. |
| A2 | Không thấy vấn đề | Contract không đặt giới hạn độ lớn; T03 có 21 chữ số. |
| B1–B3 | Không thấy vấn đề | Thử `"1.2.3."` (B), `"1.2.3 "` (C), `"0.00.0"` (D). |
| B4 | Không thấy vấn đề | Đã kiểm T01–T19. |
| B5 | Không thấy vấn đề | T20 chữ số Ả Rập (không ASCII), T21 null. |
| B6 | Không thấy vấn đề | Xem điểm 9 ở trên về quy ước thành phần rỗng so với R07. |

## R05 — JSON number token

**Bản nháp của AI:**

```
- hợp lệ: số nguyên (0 hoặc 1-9 rồi chữ số), có thể có dấu trừ
- hợp lệ: có phần thập phân
- hợp lệ: có phần mũ (e/E, dấu tùy chọn)
- hợp lệ: có cả hai
- không hợp lệ: chuỗi rỗng
- không hợp lệ: thiếu phần nguyên (".5", "-")
- không hợp lệ: số 0 đứng đầu ("01")
- không hợp lệ: dấu cộng ở đầu
- không hợp lệ: dấu chấm không có chữ số theo sau ("1.")
- không hợp lệ: phần mũ không có chữ số ("1e", "1e+")
- không hợp lệ: khoảng trắng đầu hoặc cuối
- không hợp lệ: ký tự thừa khác (hex, NaN, hai số)
```

**So với bảng chuẩn:** tương đương. Bốn dòng hợp lệ của AI là refinement của A. "Rỗng", "thiếu phần nguyên", "dấu cộng", khoảng trắng đầu → B; "01" → C; "1." → D; "1e" → E; khoảng trắng cuối và ký tự thừa → F.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | Xem điểm 8: `"00"` vào C là lựa chọn theo thứ tự scan. |
| A2 | Không thấy vấn đề | T08 `"0E+009"` hợp lệ vì luật số 0 đứng đầu chỉ áp cho phần nguyên; T11 `"1e400"` hợp lệ vì contract loại giới hạn số; T17, T29, T30 khoảng trắng đều Invalid. |
| B1–B3 | Không thấy vấn đề | Thử `"1.2e"` (E), `"0."` (D), `"-0x"` (F). |
| B4 | Không thấy vấn đề | Đã kiểm T01–T34 và T37. Các ca ở biên: T16 `"- 1"` (B), T25 `"1.e2"` (D), T28 `"1e--2"` (E), T34 `"0x10"` (F, không phải C). |
| B5 | Không thấy vấn đề | T35 không ASCII, T36 không phải chuỗi. |
| B6 | Không thấy vấn đề | |

## R06 — Calendar date

**Bản nháp của AI:**

```
- năm < 1: Invalid
- năm > 9999: Invalid
- tháng < 1: Invalid
- tháng > 12: Invalid
- ngày < 1: Invalid
- tháng 31 ngày, 1 <= ngày <= 31: Valid; ngày > 31: Invalid
- tháng 30 ngày, 1 <= ngày <= 30: Valid; ngày = 31 trở lên: Invalid
- tháng 2 năm thường, ngày <= 28: Valid; ngày >= 29: Invalid
- tháng 2 năm nhuận, ngày <= 29: Valid; ngày >= 30: Invalid
- năm nhuận gồm: chia hết 4 không chia hết 100; chia hết 400. Năm thế kỷ không chia hết 400 là năm thường.
```

**So với bảng chuẩn:** bản nháp mịn hơn ở phía Invalid (tách hai phía của năm, tháng, và tách `ngày > L` theo loại tháng); bảng chuẩn gộp thành A, B, H. Phía Valid trùng D–G. Bản nháp không đặt thứ tự ưu tiên khi nhiều trường cùng sai.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | Thứ tự năm → tháng → ngày chỉ để gán ID. Xem điểm 5: Valid tách 4 dòng nhưng `day > L` chỉ một dòng H. |
| B1–B3 | Không thấy vấn đề | Thử `(0,13,0)` (A), `(2024,13,0)` (B, là T04), `(2023,2,29)` (H). |
| B4 | Không thấy vấn đề | Đã kiểm T01–T21 và T25–T32. T13/T17 (1900), T15 (2000), T18 (2100) đúng luật thế kỷ. |
| B5 | Không thấy vấn đề | T22 bool, T23 chuỗi, T24 thiếu đối số. |
| B6 | Xem điểm 5 | |

## R07 — Strict IPv4 network

**Bản nháp của AI:**

```
- Valid: 4 octet chuẩn 0-255, prefix chuẩn 0-32, các bit host bằng 0
- Invalid: số dấu / khác 1 (không có, mà không thuộc dạng bị loại; hoặc từ 2 trở lên)
- Invalid: số octet khác 4
- Invalid: octet rỗng hoặc có ký tự không phải chữ số
- Invalid: octet có số 0 thừa ở đầu
- Invalid: octet > 255
- Invalid: prefix rỗng, có dấu hoặc ký tự không phải chữ số
- Invalid: prefix có số 0 thừa ở đầu
- Invalid: prefix > 32
- Invalid: có bit host khác 0
- ngoài phạm vi: IPv6; mask dạng chấm sau dấu /; bốn nhóm chữ số không có dấu /
```

**So với bảng chuẩn:** tương đương. Hai dòng đầu của AI là B; octet rỗng/không phải số và số 0 thừa là C; hai dòng prefix sai cách viết là E.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề, trừ điểm 2 | T09 `abc`, T10 `192.0.2` vào B; T33 `192.0.2.0` ngoài phạm vi: đúng câu chữ v0.2. Dạng `[2001:db8::]/32` (T30) là diễn giải. |
| A2 | Không thấy vấn đề | T01 `0.0.0.0/0` Valid; T25, T28 có bit host ở /0 nên G; T04 /32 Valid. T14 `192.0.256.x/33` vào C vì cách viết được xét trước giá trị. |
| B1–B3 | Không thấy vấn đề | Thử `"1.2.3.4/1.2.3"` (E, không phải mask bốn nhóm), `"192.0.2.0/24/32"` (B). |
| B4 | Không thấy vấn đề | Đã kiểm T01–T28 và T35–T38. T03 `192.0.2.254/31` Valid, T27 `192.0.2.255/31` G. |
| B5 | Xem điểm 2 | T31, T32 mask dạng chấm; T33 thiếu prefix; T34 không phải chuỗi. |
| B6 | Không thấy vấn đề | Xem điểm 9 về octet rỗng. |

## R08 — Numeric schema constraints

**Bản nháp của AI:**

```
- không phải số JSON (bool, chuỗi, null, mảng, object): Invalid
- số < 0: Invalid
- số >= 100: Invalid
- số trong [0, 100) không là bội của 2.5: Invalid
- số trong [0, 100) là bội của 2.5: Valid
```

**So với bảng chuẩn:** trùng 5 dòng.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | T07, T08 bool vào B; T15 `100` vào D; T04 `2.500` và T05 `25e-1` Valid. |
| B1–B3 | Không thấy vấn đề | Số ngoài khoảng mà vẫn là bội (T13 `-2.5`, T17 `102.5`) vào C, D chứ không vào E. |
| B4 | Không thấy vấn đề | Đã kiểm T01–T23 bằng số học chính xác. T02 `-0.0` Valid; T14 `-1e-400` C; T19 `1e-400` E; T22 `99.99…9` E. |
| B5 | Không thấy vấn đề | Không có fixture ngoài phạm vi (file JSON không biểu diễn được NaN/Infinity, đã ghi trong `R08.md`). |
| B6 | Không thấy vấn đề | |

## R09 — Numeric form control

**Bản nháp của AI:**

```
- trạng thái rỗng: Invalid
- bad input: Invalid
- số < 0: Invalid
- số > 100: Invalid
- số trong [0, 100] không là bội nguyên của 10: Invalid
- số trong [0, 100] là bội nguyên của 10 (0, 10, ..., 100): Valid
```

**So với bảng chuẩn:** trùng 6 dòng.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | Contract nêu riêng "empty" và "bad numeric input"; T01 `0` và T05 `100` Valid. Cách mã hóa `{"state":…}` là biểu diễn của fixture, không thêm hành vi. |
| B1–B3 | Không thấy vấn đề | T09 `-10` là bội nhưng ngoài khoảng, vào D. |
| B4 | Không thấy vấn đề | Đã kiểm T01–T19, T23, T24. T23 `0e999…` bằng 0, Valid; T24 `80E10` vào E. |
| B5 | Không thấy vấn đề | T20 null, T21 trạng thái lạ, T22 Infinity ("finite decimal"). |
| B6 | Không thấy vấn đề | |

## R10 — Version precedence

**Bản nháp của AI:**

```
- major khác nhau: so major theo số
- major bằng, minor khác: so minor theo số
- major, minor bằng, patch khác: so patch theo số
- core bằng, chỉ một bên có prerelease: bên không có prerelease lớn hơn
- core bằng, cả hai có prerelease, chỗ khác nhau đầu tiên là hai số: so theo số
- ... một số một chữ: số nhỏ hơn
- ... hai định danh chữ: so theo thứ tự ASCII
- mọi định danh chung bằng nhau, một bên dài hơn: bên dài hơn lớn hơn
- bằng nhau hoàn toàn (kể cả khi build metadata khác): 0
- ngoài phạm vi: version sai cú pháp
```

**So với bảng chuẩn:** trùng 9 dòng A–I.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | |
| A2 | Không thấy vấn đề | Mỗi dòng A–H có fixture cho cả hai chiều. |
| A3 | Không thấy vấn đề | T20, T21 chỉ khác build metadata, kết quả 0; T22–T27 version sai cú pháp là ngoài phạm vi. |
| B1–B3 | Không thấy vấn đề | Thử `1.0.0-alpha.1` với `1.0.0-alpha.1.0` (H), `1.0.0-1` với `1.0.0-a` (F). |
| B4 | Không thấy vấn đề | Đã kiểm T01–T21. T13 `01a` là định danh chữ nên lớn hơn `999`; T15 `a` lớn hơn `-` (0x2D); T16 `aa` lớn hơn `a` theo thứ tự từ điển (G, không phải H). |
| B5 | Không thấy vấn đề | |
| B6 | Không thấy vấn đề | |

## R11 — Recurrence rule validation

**Bản nháp của AI:**

```
- Valid: FREQ hợp lệ, các phần tùy chọn (nếu có) đều hợp lệ
- Invalid: khóa trùng
- Invalid: khóa lạ (kể cả viết thường)
- Invalid: thiếu FREQ
- Invalid: FREQ ngoài bốn giá trị (kể cả viết thường)
- Invalid: có cả COUNT và UNTIL
- Invalid: COUNT sai dạng (dấu, khoảng trắng, rỗng)
- Invalid: COUNT = 0 hoặc > 2147483647
- Invalid: INTERVAL sai dạng / ngoài khoảng (như COUNT)
- Invalid: UNTIL sai định dạng (thiếu Z, t/z thường, sai độ dài)
- Invalid: UNTIL ngày không có thật (30/2, tháng 13), năm 0000
- Invalid: UNTIL giờ > 23, phút hoặc giây > 59
- Invalid: BYMONTH rỗng, phần tử sai dạng (01, +1), ngoài 1-12
- Invalid: BYMONTHDAY có 0, ngoài -31..31, phần tử sai dạng
- Invalid: BYMONTHDAY đi với WEEKLY
- Invalid: BYDAY token lạ, ordinal 0, ordinal ngoài -53..53, sai dạng (+1MO, 01MO)
- Invalid: BYDAY có ordinal mà FREQ là DAILY hoặc WEEKLY
```

**So với bảng chuẩn:** cùng các nguyên nhân lỗi. Bản nháp tách COUNT thành sai dạng và ngoài khoảng (bảng chuẩn gộp vào G), tách UNTIL thành ba (bảng chuẩn hai: I, J). Bản nháp không đặt thứ tự ưu tiên và không nghĩ tới danh sách rỗng cho BYMONTHDAY/BYDAY.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | Cả bốn ý đều có trong contract v0.2. Fixture: T07, T08 (khóa lạ, khóa viết thường), T02 và T06 (số 0 đứng đầu), T04 và T23 (năm 0001 và 0000), T20 (`z` thường). Xem điểm 7 về các ca hoa thường chưa có fixture. |
| A2 | Không thấy vấn đề | T25 `01,12`, T29 `-01`, T32 `+1FR` đều sai dạng. Thứ tự B→O chỉ gán ID. Xem điểm 3 về danh sách rỗng. |
| B1–B3 | Không thấy vấn đề | Thử WEEKLY + BYMONTHDAY `0` (L, không phải M), `[["freq","DAILY"]]` (B, không phải D). |
| B4 | Không thấy vấn đề | Đã kiểm T01–T35 và T39–T55. T02 dùng mọi phần tùy chọn ở biên; T21 `19000229` J; T34 WEEKLY + `1FR` O. |
| B5 | Không thấy vấn đề | T36 object, T37 cặp thiếu phần tử, T38 giá trị không phải chuỗi. |
| B6 | Xem điểm 4 | |

## R12 — Stored cookie selection

**Bản nháp của AI:**

```
- Send: chưa hết hạn (session, hoặc expiry > now), khớp host, khớp path, và (không secure hoặc HTTPS)
- DoNotSend: persistent và expiry <= now (kể cả bằng)
- DoNotSend: host-only mà host khác domain (kể cả subdomain)
- DoNotSend: cookie domain mà host không bằng và không là hậu tố có dấu chấm (nota.test; host là cha của domain)
- DoNotSend: path không khớp (/apple so với /app; request path ngắn hơn cookie path)
- DoNotSend: cookie secure mà request là HTTP
```

**So với bảng chuẩn:** tương đương. Hai dòng host của AI nằm trong R12-B. Bản nháp không đặt thứ tự T → H → P → S.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | T02 `expiry = now` là hết hạn; T13 `100.002 > 100.001` gửi. Contract không nêu độ phân giải thời gian, so chính xác là cách đọc tự nhiên. |
| A2 | Không thấy vấn đề | T23, T24 có dấu chấm cuối, contract v0.2 loại. |
| A3 | Không thấy vấn đề | T03 sai cả bốn điều kiện, vào A. Biên domain: T05, T06, T25. Biên path: T07, T08, T09. |
| B1–B3 | Không thấy vấn đề | |
| B4 | Không thấy vấn đề | Đã kiểm T01–T17 và T25. T09 `/app%2Fnext`: ký tự sau tiền tố là `%`, không khớp. T14 subdomain với cookie domain và `/app/next` gửi. |
| B5 | Không thấy vấn đề | T18 IP, T19 dấu chấm đầu, T20 persistent thiếu expiry, T21 path tương đối, T22 scheme lạ. |
| B6 | Không thấy vấn đề | |

## R13 — Conditional HTTP request decision

**Bản nháp của AI:**

```
- có If-Match và không khớp mạnh (tag yếu không bao giờ khớp; * luôn khớp): 412
- không có If-Match, có If-Unmodified-Since, last-modified > ngày đó: 412
- qua hai bước trên, có If-None-Match và khớp (so yếu; * khớp), GET/HEAD: 304
- như trên, PUT: 412
- không có If-None-Match, GET/HEAD, có If-Modified-Since, last-modified <= ngày đó: 304
- còn lại: Proceed (gồm: If-Match khớp thì bỏ qua If-Unmodified-Since; có If-None-Match không khớp thì bỏ qua If-Modified-Since; PUT bỏ qua If-Modified-Since)
```

**So với bảng chuẩn:** trùng 6 dòng A–F.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | Ngày là số nguyên epoch giây, hợp với "whole-second resolution". |
| A2 | Không thấy vấn đề | T01 tag yếu trong If-Match không khớp; T03 `"*"` có ngoặc kép là tag thường; T13, T14 If-Match khớp che If-Unmodified-Since; T15 If-None-Match không khớp vẫn che If-Modified-Since; T09 PUT 412. |
| B1–B3 | Không thấy vấn đề | |
| B4 | Không thấy vấn đề | Đã kiểm T01–T18 và T26. T10 biên bằng (304), T17 PUT với If-Unmodified-Since bằng last-modified (Proceed). Xem điểm 6. |
| B5 | Không thấy vấn đề | T19 etag yếu, T20 danh sách rỗng, T21–T22 tag sai dạng, T23 POST, T24 ngày không nguyên, T25 Range. |
| B6 | Không thấy vấn đề | |

## R14 — Single byte range resolution

**Bản nháp của AI:**

```
- Invalid: sai cú pháp (rỗng, "-", không có gạch, nhiều gạch, ký tự lạ, khoảng trắng, số không chuẩn như 01)
- Invalid: dạng đóng có end < start (xét trước L, kể cả khi L = 0)
- L = 0 và cú pháp hợp lệ: Unsatisfiable
- L > 0, dạng đóng hoặc mở, start >= L: Unsatisfiable
- L > 0, suffix 0: Unsatisfiable
- L > 0, đóng, end <= L-1: [start, end]
- L > 0, đóng, end >= L: [start, L-1]
- L > 0, mở, start < L: [start, L-1]
- L > 0, suffix 0 < s < L: [L-s, L-1]
- L > 0, suffix s >= L: [0, L-1]
- ngoài phạm vi: có dấu phẩy, bắt đầu bằng bytes= hoặc Range:
```

**So với bảng chuẩn:** trùng 10 dòng A–J.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề, trừ điểm 1 | T04 `01-2`, T05 `-01` Invalid. Guard bỏ qua space/tab và hoa thường là phần rộng hơn câu chữ. |
| A2 | Không thấy vấn đề | T08, T09 cú pháp và `end < start` được xét trước `L = 0`; T10 `11-10` Invalid dù start ≥ L; T13 `L = 0` với suffix dương Unsatisfiable; T19 cắt về `[2,9]`. |
| B1–B3 | Không thấy vấn đề | |
| B4 | Không thấy vấn đề | Đã kiểm T01–T24 và T31. Biên: T14 `start = L`, T17 `9-9`, T23 `s = L`, T22 `s = L-1`. |
| B5 | Xem điểm 1 | T25–T27 đúng ba dạng contract loại; T28 L âm, T29, T30 sai kiểu. |
| B6 | Không thấy vấn đề | Xem điểm 5 về F/G và I/J. |

## R15 — Conditional postal address

**Bản nháp của AI:**

```
- không phải object: Invalid
- object thiếu postal_code: Invalid
- postal_code không phải chuỗi: Invalid
- country có mặt nhưng không phải chuỗi: Invalid
- country là chuỗi khác United States và Canada: Invalid
- country vắng hoặc United States, mã 5 chữ số hoặc 5+4: Valid
- country vắng hoặc United States, mã khác: Invalid
- country Canada, mã dạng A1A 1A1: Valid
- country Canada, mã khác (chữ thường, thiếu khoảng trắng, mã Mỹ): Invalid
```

**So với bảng chuẩn:** khác ở hai chỗ. AI gộp "country vắng" với "United States"; bảng chuẩn tách thành E/F và G/H. AI tách country sai kiểu và sai giá trị; bảng chuẩn gộp vào D.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | Giá trị mặc định là hành vi contract nêu riêng, nên tách E/G có căn cứ; Adjudication cho phép model gộp. Bản nháp của AI đã gộp, tức một model gộp như vậy là điều dễ gặp. T11 kiểm việc không sửa input và bỏ qua thuộc tính thừa. |
| B1–B3 | Không thấy vấn đề | Thử `{"country":"Mexico"}` (B, vì `postal_code` được xét trước). |
| B4 | Không thấy vấn đề | Đã kiểm T01–T28. T20 `D0F 0Q0` Valid vì contract bỏ luật chữ cái cấm; T18 chữ số toàn chiều rộng, T19 gạch en đều Invalid; T13, T27 có `\n` cuối Invalid. |
| B5 | Không thấy vấn đề | Miền là "any JSON value", nên không có fixture ngoài phạm vi. |
| B6 | Không thấy vấn đề | |

## P01 — Factorial

**Bản nháp của AI:**

```
- int >= 0 (kể cả 0): n!
- int < 0: ValueError
- float (kể cả float có giá trị nguyên, inf, nan), str, None: TypeError
- ngoài phạm vi: bool, kiểu khác
```

**So với bảng chuẩn:** trùng 3 dòng.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1, A2 | Không thấy vấn đề | Ba obligation ứng với ba hành vi contract nêu. Đây là lựa chọn độ mịn của nhóm (mục P10 của phiếu protocol); xem điểm 5. |
| A3 | Không thấy vấn đề | Contract cho phép kiểu float không giới hạn; T11 `1e400` thành `inf` khi đọc JSON, TypeError. |
| B1–B3 | Không thấy vấn đề | |
| B4 | Không thấy vấn đề | Đã kiểm T01–T14. T04 `20! = 2432902008176640000`; T08 `-3.0` là TypeError chứ không phải ValueError. |
| B5 | Không thấy vấn đề | T15 bool, T16, T17 kiểu khác. |
| B6 | Xem điểm 5 | |

## P02 — CSV record parser

**Bản nháp của AI:**

```
- hợp lệ: chỉ có field không ngoặc
- hợp lệ: field rỗng (đầu, giữa, cuối sau dấu phẩy cuối)
- hợp lệ: field trong ngoặc kép đơn giản
- hợp lệ: field trong ngoặc có dấu phẩy
- hợp lệ: field trong ngoặc có cặp "" (một dấu ngoặc)
- hợp lệ: field trong ngoặc có CRLF
- hợp lệ: khoảng trắng được giữ nguyên
- Invalid: dấu ngoặc trần trong field không ngoặc
- Invalid: ngoặc không đóng
- Invalid: có ký tự sau ngoặc đóng trước dấu phẩy/kết thúc
- Invalid: CRLF ngoài ngoặc
- Invalid: ký tự không in được (ở bất kỳ đâu)
- ngoài phạm vi: CR hoặc LF đứng riêng, chuỗi rỗng, không ASCII, có record separator ở cuối
```

**So với bảng chuẩn:** bản nháp thô hơn. AI gộp ba vị trí field rỗng (B3, B4, B5) thành một, gộp ký tự không in được ngoài và trong ngoặc (B16, B17), không tách "nhiều field" (B2) khỏi "field không ngoặc" (B1), và **thiếu field rỗng trong ngoặc** (B7). 17 feature của bảng chuẩn đều có căn cứ trong contract.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | B17 suy ra từ câu "printable ASCII other than double quote and embedded CRLF are data". Space sau ngoặc đóng (T23) là "text outside a closed quoted field". DEL (T24) không thuộc U+0020–U+007E. |
| A2 | Không thấy vấn đề | Feature chồng lấn nên không thể gộp chung mẫu số với partition; đây là lựa chọn của nhóm (mục P3, P11 của phiếu protocol). |
| B1, B3 | Không thấy vấn đề | |
| B2 | Không áp dụng nguyên văn | P02 cố ý dùng feature chồng lấn. Điều kiểm được là "mọi input trong miền có ít nhất một feature": đúng với các input AI thử. |
| B4 | Không thấy vấn đề | Đã kiểm T01–T25. T18 `","` cho `["",""]`; T19 `""""` cho một field là `"`; T21 `" "` giữ khoảng trắng. |
| B5 | Không thấy vấn đề | T27, T28 CR/LF đứng riêng; T31 CRLF ở cuối là record separator; T26 rỗng; T29 không ASCII. |
| B6 | Không thấy vấn đề | |

## P03 — Inventory update

**Bản nháp của AI:**

```
- Sulfuras: không đổi (s, 80)
- Normal, s > 0: (s-1, max(0, q-1))
- Normal, s <= 0: (s-1, max(0, q-2))
- Brie, s > 0: (s-1, min(50, q+1))
- Brie, s <= 0: (s-1, min(50, q+2))
- Backstage, s > 10: (s-1, min(50, q+1))
- Backstage, 6 <= s <= 10: (s-1, min(50, q+2))
- Backstage, 1 <= s <= 5: (s-1, min(50, q+3))
- Backstage, s <= 0: (s-1, 0)
- ngoài phạm vi: q ngoài khoảng, Sulfuras với q khác 80, loại item khác
```

**So với bảng chuẩn:** bản nháp thô hơn: 9 dòng có công thức `clamp`, so với 16 dòng của bảng chuẩn (mỗi chế độ tách thêm dòng chạm biên). Mục Adjudication của `P03.md` ghi một luật gộp có `clamp` đúng phủ cả cặp, nên hai cách tương đương về hành vi.

| Mục | Ý kiến AI | Ghi chú |
|---|---|---|
| A1 | Không thấy vấn đề | Luật biên: khi phép cập nhật thường cho đúng giá trị biên thì thuộc dòng thường (T04, T08, T10, T13, T17, T20, T23). Input ngoài khoảng là "out of scope, not rejection cases" theo đúng chữ contract. |
| B1–B3 | Không thấy vấn đề | Ngày 0 thuộc chế độ `s <= 0` cho cả ba loại (T05, T08, T12, T13, T25). |
| B4 | Không thấy vấn đề | Đã kiểm T01–T28. Các ngưỡng Backstage: T16–T18 (`s = 11`), T19 (`s = 10`), T20–T21 (`s = 6`), T22 (`s = 5`), T23–T24 (`s = 1`), T25 (`s = 0`). |
| B5 | Không thấy vấn đề | T29 `q = 51`, T30 Sulfuras `q = 50`, T31 Conjured, T32 ngày không nguyên. |
| B6 | Xem điểm 5 | |
