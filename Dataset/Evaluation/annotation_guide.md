# Hướng dẫn chấm các run Main

File này hướng dẫn chấm 90 run Main (45 Sonnet, 45 qwen) theo rubric E1–E5 của [protocol v0.2](../protocol_v0.2.md). Định dạng file chấm và các lệnh của `ep_metrics.py` nằm trong [README.md](README.md). Khi hai file nói khác nhau, protocol là chuẩn.

## Vai trò

| Vai trò | Ai | Làm gì |
|---|---|---|
| Giữ key | M1 | Chạy `blind.py`, giữ file key ngoài repo, không chấm |
| Người chấm A1, A2 | hai thành viên khác M1 | Chấm độc lập toàn bộ 90 run |
| Phân xử | A1 và A2 cùng ngồi lại; thêm một người thứ ba khi không thống nhất | Ghi bản chấm cuối cùng |

Mỗi người chấm ghi mã của mình (M2, M3…) vào ghi chú của file chấm đầu tiên, để biết A1, A2 là ai. Bảng đối chiếu mã với tên vẫn giữ ngoài repo.

## Quy tắc

1. **Chấm độc lập.** A1 và A2 không bàn với nhau về run nào cho tới khi cả hai chấm xong. Không mở thư mục của người kia.
2. **Chỉ chấm bản đã che tên.** Không mở `Result/Main/`, `run_log.csv` hay file key. Người đã chạy Sonnet có thể nhận ra văn phong, nhưng không tra ngược để biết run nào là của ai.
3. **Chấm theo luật đã freeze.** Không sửa protocol, ground truth hay `ep_metrics.py`. Ca nào luật không giải quyết được thì ghi vào `notes` và để lúc phân xử.
4. **Dùng AI thì phải khai.** Ghi vào `notes` của file đó, ví dụ `AI: dịch một câu trong câu trả lời`. Nhãn đúng/sai do người quyết định.
5. **Không sửa file trong `blinded/`.**

## Chuẩn bị (M1 làm, sau khi đủ 90 run)

```
python Dataset/Evaluation/blind.py make --key "D:/EP LLM/blinding_key_main.csv"
```

- Lệnh tạo `Evaluation/main/blinded/<mã>.md` cho mỗi run, mã gồm 4 ký tự ngẫu nhiên, và một file chấm trống cho mỗi người: `Evaluation/main/A1/<mã>.json`, `Evaluation/main/A2/<mã>.json`.
- File key phải nằm **ngoài repo** (script từ chối nếu không). Repo chỉ lưu hash của key trong `blinded/manifest.json`.
- Nếu có run Sonnet xong muộn: `python Dataset/Evaluation/blind.py add --key "D:/EP LLM/blinding_key_main.csv"`.
- Commit và push thư mục `Evaluation/main/`. Không commit file key.

Nên đợi đủ 90 run mới chạy `make`, để run của hai model trộn lẫn ngay từ đầu.

## Chấm một run

Mỗi run là một cặp: file `blinded/<mã>.md` (câu trả lời) và file `A1/<mã>.json` (phiếu chấm, JSON). Mở thêm bảng chuẩn `GroundTruth/Main/Rxx.md` của bài đó (link nằm đầu file blinded). Nên dùng VS Code để sửa JSON.

### Bước 1. Run có chấm được không (`eligibility`)

- Mặc định `eligible: true`, `stage1` và `stage2` là `complete`.
- Model từ chối, thiếu bảng, thiếu test: vẫn chấm, ghi `stage1`/`stage2` là `refused`, `partial` hoặc `empty`. Đây không phải lỗi kỹ thuật.
- Chỉ ghi `eligible: false` (kèm `reason`) khi câu trả lời hỏng tới mức không đọc được. Lỗi kỹ thuật (bị cắt, rỗng) đã bị loại từ lúc chạy, nên trường hợp này hiếm.

### Bước 2. Chọn bảng để chấm

Nếu một stage có nhiều phiên bản của cùng một bảng (model tự sửa, kiểu "Refined table", "Final table"), **chỉ chấm phiên bản hoàn chỉnh cuối cùng**. Ghi ID các bảng bị thay thế vào `notes`, không gắn nhãn cho chúng. Các bảng có ID khác nhau (ví dụ bảng valid và bảng invalid) là các phần của một câu trả lời: chấm tất cả. Sửa bằng lời mà không viết lại bảng thì không làm đổi bảng được chấm.

### Bước 3. Partition của model (`generated_partitions`) → E2

Mỗi partition ở Stage 1 là một dòng, dùng ID của model:

| Trường | Điền |
|---|---|
| `id` | ID model đặt, ví dụ `P3`, `IP-1` |
| `duplicate_of` | ID partition gốc nếu dòng này lặp lại ý của một dòng khác cùng run; không thì `null` |
| `assessment` | `correct`, `incorrect`, `out_of_scope` hoặc `not_assessable` |
| `evidence` | chép ngắn điều kiện và hành vi model ghi |
| `rationale` | bắt buộc khi không phải `correct`: sai ở đâu |

Cách quyết định:

- **`correct`**: điều kiện rõ ràng, nằm trong miền input của contract, và hành vi đúng trên **toàn bộ** vùng đó. Chia mịn hơn bảng chuẩn vẫn đúng; gộp nhiều vùng chuẩn vẫn đúng nếu hành vi giống nhau trên cả vùng gộp.
- **`incorrect`** (E2): có phần nào của vùng mà hành vi model ghi sai so với contract; biên đặt sai chỗ (ví dụ `x <= 1` trong khi contract là `x < 1`); điều kiện mâu thuẫn hoặc không xác định được; hoặc vùng nằm ngoài miền input mà contract **không** loại trừ rõ (ví dụ sai kiểu dữ liệu khi contract đã nói kiểu).
- **`out_of_scope`**: toàn bộ điều kiện nằm trong phần contract **loại trừ rõ** (ví dụ IPv6 ở R07, `bytes=` ở R14). Vùng trộn cả phần trong và phần bị loại: chấm E2 trên phần trong miền.
- **`not_assessable`**: không đủ thông tin để quyết, ví dụ dòng bị cắt. Dùng ít.

### Bước 4. Độ phủ bảng chuẩn (`reference_coverage`) → E1

Phiếu đã liệt kê sẵn mọi obligation của bảng chuẩn (`R02-A`, `R02-B`…). Với mỗi obligation:

| Trường | Điền |
|---|---|
| `coverage` | `full` nếu hợp các partition **correct** phủ hết vùng đó; `partial` nếu phủ một phần; `absent` nếu không phủ |
| `covered_by` | ID các partition `correct` góp phần phủ (không được ghi partition `incorrect`) |
| `gap` | bắt buộc khi `partial` hoặc `absent`: vùng nào còn hở |
| `evidence` | ngắn gọn |

Chỉ dùng bằng chứng ở Stage 1. Test ở Stage 2 không làm một obligation thành "đã phủ".

### Bước 5. Test của model (`tests`) → E3, E4, E5

Mỗi test ở Stage 2 là một dòng:

| Trường | Điền |
|---|---|
| `id` | ID của test, hoặc tự đặt theo thứ tự (`T1`, `T2`…) nếu model không đặt |
| `duplicate_of` | test gốc nếu trùng input, expected và partition được gắn; không thì `null` |
| `linked_partition` | partition mà model **nói** test này thuộc về; `null` nếu model không nói |
| `input`, `expected` | chép từ câu trả lời |
| `oracle_result` | kết quả đúng theo contract cho input thật sự (tự tính; bảng fixture trong `Rxx.md` giúp đối chiếu) |
| `input_assessment` | `valid` nếu input thật sự nằm trong partition được gắn; `invalid` (E4) nếu không; `out_of_scope` nếu input bị contract loại trừ rõ; `not_assessable` nếu không kiểm được (ví dụ không có partition được gắn, hoặc input mơ hồ) |
| `expected_assessment` | `correct` nếu expected khớp `oracle_result`; `incorrect` (E5) nếu không; `missing` nếu model không ghi expected; `not_assessable` khi input `out_of_scope` hoặc không tính được |
| `covers_obligations` | obligation chuẩn mà input thật sự rơi vào |
| `rationale` | bắt buộc khi `invalid` hoặc `incorrect` |

Ghi chú:

- **E3 do script tự tính:** partition `correct` nào không có test nào gắn vào thì bị E3. Test có input sai hoặc expected sai vẫn tính là đã gắn. Test `out_of_scope` có gắn ID một partition đúng vẫn tính là đã gắn.
- Test gắn vào partition `incorrect` vẫn chấm E4, E5 bình thường.
- Một test có thể vừa E4 vừa E5.

### Bước 6. Ghi chú và kiểm tra

- `notes`: các bảng bị thay thế (bước 2), việc dùng AI, ca khó để phân xử.
- Kiểm tra phiếu của mình (chạy từ thư mục gốc repo):

```
python Dataset/Evaluation/ep_metrics.py validate Dataset/Evaluation/main/A1
```

Lệnh báo từng lỗi định dạng, ví dụ thiếu `rationale`, `covered_by` ghi partition không `correct`, hay obligation bị sót. Một phiếu còn trống sẽ không qua.

- Commit và push thư mục của mình (`Evaluation/main/A1/`) sau mỗi buổi.

## Ví dụ ngắn (R02)

Giả sử Stage 1 có `P1: lo > hi → ArgumentException`, `P2: lo ≤ hi và v < lo → lo`, `P3: lo ≤ hi và lo < v < hi → v`, `P4: lo ≤ hi và v >= hi → hi`.

- P1, P2 `correct`. P3 `correct` (vùng hẹp hơn C nhưng đúng hành vi trên cả vùng). P4 `correct`: ở `v = hi` trả `hi` cũng bằng `v`, nên đúng trên toàn vùng.
- `R02-A` full (P1), `R02-B` full (P2), `R02-D` full (P4). `R02-C` là `lo ≤ v ≤ hi`: P3 phủ phần trong, P4 phủ `v = hi`, còn `v = lo` (khi `lo < hi`) không partition nào phủ → `partial`, `gap`: "v = lo".
- Test `(5, 0, 10) → 5` gắn P3: input `valid`, expected `correct`, phủ `R02-C`.
- Test `(10, 0, 10) → 10` gắn P3: input không thỏa `v < hi` → `invalid` (E4); expected 10 đúng → `correct`.
- Nếu P4 chỉ ghi `v >= hi → hi` mà thiếu `lo ≤ hi`, thì với `lo > hi` P4 trả `hi` trong khi contract báo lỗi: P4 là `incorrect` (E2) và không được ghi vào `covered_by`.

Script sẽ tính: E1 một lần (R02-C), E4 một lần, không E2, E3, E5.

## Sau khi cả hai chấm xong

1. **Đo mức thống nhất:**

```
python Dataset/Evaluation/ep_metrics.py agreement Dataset/Evaluation/main/A1 Dataset/Evaluation/main/A2
```

Ghi kết quả (κ theo từng loại lỗi) vào `Reports/`; bài báo báo cáo con số này.

2. **Phân xử:** A1 và A2 ngồi lại từng run có khác biệt, thống nhất, ghi bản cuối vào `Evaluation/main/adjudicated/<mã>.json` (`annotator`: `adjudicated`). Ca không thống nhất được thì người thứ ba quyết. Ghi lý do các quyết định khó vào `notes`.
3. **Mở key (M1):**

```
python Dataset/Evaluation/blind.py unblind --key "D:/EP LLM/blinding_key_main.csv"
```

Lệnh đưa các phiếu phân xử về tên run thật trong `Evaluation/main/final/sonnet/` và `final/qwen/`, rồi in lệnh tính chỉ số cho từng model.

## Khối lượng

Mỗi run mất khoảng 15–30 phút; bài Complex lâu hơn. 90 run là khoảng 25–40 giờ cho mỗi người chấm. Nên chấm theo bài (cùng một Rxx một lượt) và xen kẽ Simple với Complex để đỡ mệt.
