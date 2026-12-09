"""Create one review form per reference (R01-R15, P01-P03) and a protocol approval form.

Usage: python Dataset/Freeze/make_review_forms.py
Forms go to Dataset/GroundTruth/Review/. Existing forms are never overwritten.
The specific questions come from the "pending independent review" column of the registers.
"""

import re

import freezekit as fk

CASES = {
    **{r: "GroundTruth/Main/cases_R01_R05.json" for r in fk.MAIN_IDS[:5]},
    **{r: "GroundTruth/Main/cases_R06_R10.json" for r in fk.MAIN_IDS[5:10]},
    **{r: "GroundTruth/Main/cases_R11_R15.json" for r in fk.MAIN_IDS[10:]},
    **{r: "GroundTruth/Pilot/cases_P01_P03.json" for r in fk.PILOT_IDS},
}
DECIDE = "[Đồng ý / Không đồng ý]"

GENERAL = [
    "Bảng partition chỉ dùng điều kiện có trong contract; không thêm hành vi mà contract không nói.",
    "Các vùng không chồng lấn (mỗi input thuộc đúng một partition chuẩn) và cùng nhau phủ hết miền input.",
    "Kết quả mong đợi (expected) của từng partition đúng theo contract.",
    "Đã xem ít nhất 5 fixture, trong đó có fixture nằm ở biên giữa hai partition; input và expected đều đúng.",
    "Input bị contract loại trừ hoặc nằm ngoài phạm vi được xử lý đúng (scope guard, `out_of_scope`).",
    "Độ mịn của các obligation dùng để tính E1 hợp lý: không gộp hai hành vi khác nhau, không tách vô cớ.",
]

PROTOCOL_ITEMS = [
    ("Định nghĩa E1–E5 và bảng đơn vị chấm (mục Annotation).", "protocol_v0.2.md#annotation"),
    ("Luật `out_of_scope` cho input bị loại trừ (amendment 2026-11-26).", "protocol_v0.2.md#annotation"),
    ("Cách báo cáo P02 theo 17 feature (mục P02 feature denominators).", "protocol_v0.2.md#p02-feature-denominators"),
    ("Cách tính F(k), Q(k), mẫu số và NA (mục Frequencies and assessability).", "protocol_v0.2.md#frequencies-and-assessability"),
    ("Hai model, nội dung prompt (bỏ câu Source), Run ID và format check (amendment 2026-12-09).", "protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure"),
    ("Luật run hỏng: lỗi kỹ thuật, tối đa 3 lần thử, không gửi \"continue\".", "protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure"),
    ("Test `out_of_scope` vẫn tạo liên kết cho E3.", "protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure"),
    ("Chỉ chấm phiên bản bảng cuối cùng trong một câu trả lời.", "protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure"),
    ("Che tên model khi chấm và cổng freeze trước Main.", "protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure"),
    ("Độ mịn của P01: 3 obligation hành vi (n!, ValueError, TypeError) thay cho 7 lớp A1–A7.", "GroundTruth/Pilot/P01.md"),
    ("Cách đọc độ phủ của P02 theo 17 feature (chốt mà không chấm thử pilot).", "GroundTruth/Pilot/P02.md"),
    ("Không cho hai người chấm thử pilot trước freeze; ca chưa rõ khi chấm Main được phân xử và ghi log "
     "(quyết định 2026-12-09).", "protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure"),
    ("Ground truth không được tác giả review từng bài. Mỗi bài được một trợ lý AI review (trạng thái "
     "REVIEWED_BY_AI, hồ sơ ở Reports/ai_prereview); bài báo nêu rõ điều này là một hạn chế.",
     "protocol_v0.2.md#amendment-2026-12-09-models-and-main-run-procedure"),
    ("Nhóm đã đọc các điểm AI review nêu ra và ghi quyết định cho từng điểm.",
     "Reports/ai_prereview/decisions.md"),
]


def questions(pending):
    """Split the register text into sentences; runtime items are handled by run_checks.py."""
    text = pending.replace("**", "")
    text = re.sub(r",? and reproduce with CPython 3\.14 or record acceptance of the runtime difference", "", text)
    parts = re.split(r"(?<=\.)\s+(?=[A-Z])", text)
    return [p.strip() for p in parts if p.strip() and "CPython 3.14" not in p]


def table(rows, first_col):
    out = [f"| # | {first_col} | Quyết định | Ghi chú |", "|---|---|---|---|"]
    out += [f"| {i} | {q} | {DECIDE} | |" for i, q in rows]
    return out


def form(rid, row, contracts):
    name = contracts.get(rid, "")
    doc = (row["register"].parent / row["doc"]).resolve().relative_to(fk.DATASET).as_posix()
    files = [("requirements.md", f"requirements.md (mục {rid})"), (doc, doc), (CASES[rid], CASES[rid])]
    specific = [(f"A{i}", q) for i, q in enumerate(questions(row["pending"]), 1)]
    general = [(f"B{i}", q) for i, q in enumerate(GENERAL, 1)]
    lines = [
        f"# Phiếu review ground truth: {rid} — {name}",
        "",
        "Cách điền: xem [Freeze/review_guide.md](../../Freeze/review_guide.md). Thay mọi ô `[...]`. "
        "Mục nào \"Không đồng ý\" thì ghi lý do ở cột Ghi chú; sau khi nhóm thảo luận, ghi cách xử lý ở mục C.",
        "",
        "## Thông tin",
        "",
        f"- Requirement: {rid}",
        "- Hình thức: [họp nhóm / cá nhân]",
        "- Người review: [mã những người tham gia, ví dụ M1, M2, M3]",
        "- Người soạn ground truth bài này có tham gia review: [Có / Không]",
        "- Dùng AI: [Không / Có: dùng để làm gì, ví dụ dịch câu hỏi]",
        "- Ngày review: [YYYY-MM-DD]",
        "- Kết luận: [REVIEWED_BY_HUMAN / CẦN SỬA]",
        "",
        "## Bản nháp tự chia",
        "",
        "Ghi các partition nhóm tự chia từ contract **trước khi** xem bảng chuẩn, mỗi dòng một partition "
        "(điều kiện và hành vi). Không chép từ bảng chuẩn hay từ AI.",
        "",
        "[điền ở đây]",
        "",
        "## Tài liệu đã xem",
        "",
        "Hash được ghi lúc tạo phiếu. Nếu file đổi sau đó, script freeze sẽ báo phải xem lại.",
        "",
        "| File | SHA-256 |",
        "|---|---|",
        *[f"| [{label}](../../{path}) | `{fk.sha256(fk.DATASET / path)}` |" for path, label in files],
        "",
        "## A. Câu hỏi riêng của bài này",
        "",
        *table(specific, "Câu hỏi (từ register)"),
        "",
        "## B. Kiểm tra chung",
        "",
        *table(general, "Nội dung"),
        "",
        "## C. Bất đồng và cách xử lý",
        "",
        "Điền sau khi nhóm thảo luận. Mỗi mục \"Không đồng ý\" ở A hoặc B cần một dòng.",
        "",
        "| Mục | Vấn đề | Nhóm quyết định | Thay đổi (commit hoặc \"không đổi\") |",
        "|---|---|---|---|",
        "",
    ]
    return "\n".join(lines)


def protocol_form():
    items = [(f"P{i}", f"{q} ([xem](../../{link}))") for i, (q, link) in enumerate(PROTOCOL_ITEMS, 1)]
    lines = [
        "# Phiếu duyệt protocol và ký duyệt freeze",
        "",
        "Cả nhóm cùng xem phiếu này trước khi freeze. Freeze khóa cả luật chấm, prompt và quy trình chạy, "
        "không chỉ ground truth. Cách điền: xem [Freeze/review_guide.md](../../Freeze/review_guide.md).",
        "",
        f"Protocol được duyệt: [protocol_v0.2.md](../../protocol_v0.2.md), SHA-256 lúc tạo phiếu "
        f"`{fk.sha256(fk.DATASET / 'protocol_v0.2.md')}`.",
        "",
        "## A. Các luật cần duyệt",
        "",
        *table(items, "Nội dung"),
        "",
        "## B. Bất đồng và cách xử lý",
        "",
        "| Mục | Vấn đề | Nhóm quyết định | Thay đổi (commit hoặc \"không đổi\") |",
        "|---|---|---|---|",
        "",
        "## C. Ký duyệt",
        "",
        "Mỗi thành viên ghi mã và ngày khi đã đồng ý với toàn bộ ground truth, protocol và kết quả review.",
        "",
        "| Thành viên | Đồng ý freeze | Ngày |",
        "|---|---|---|",
        "| [mã] | [Có / Không] | [YYYY-MM-DD] |",
        "",
    ]
    return "\n".join(lines)


def main():
    import sys
    sys.path.insert(0, str(fk.DATASET / "Runner"))
    import runkit
    contracts = {r: v[0] for r, v in runkit.load_contracts().items()}
    rows = fk.register_rows()
    fk.REVIEW.mkdir(exist_ok=True)
    made = kept = 0
    targets = [(f"review_{rid}.md", lambda rid=rid: form(rid, rows[rid], contracts)) for rid in fk.MAIN_IDS + fk.PILOT_IDS]
    targets.append(("review_protocol.md", protocol_form))
    for name, build in targets:
        path = fk.REVIEW / name
        if path.exists():
            kept += 1
            continue
        path.write_text(build(), encoding="utf-8", newline="\n")
        made += 1
    print(f"created {made} forms, kept {kept} existing forms in {fk.REVIEW.relative_to(fk.REPO)}")


if __name__ == "__main__":
    main()
