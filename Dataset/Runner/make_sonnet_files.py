"""Create the Sonnet run files with prompts and contracts already filled in.

Usage: python Dataset/Runner/make_sonnet_files.py
Creates Result/FormatCheck/sonnet/P01-P03 and Result/Main/sonnet/R01-R15 x 3.
Existing files are never overwritten.
"""

import runkit as rk

PASTE1 = "[Dán nguyên văn câu trả lời Stage 1 ở đây, thay cho dòng này. Dùng nút copy của claude.ai.]"
PASTE2 = "[Dán nguyên văn câu trả lời Stage 2 ở đây, thay cho dòng này. Dùng nút copy của claude.ai.]"


def header(req, name, run, version):
    return [
        ("Requirement ID", req),
        ("Requirement Name", name),
        ("Run ID", rk.run_id(req, "sonnet", run)),
        ("Phase", rk.phase_of(req)),
        ("Model", "[ghi đúng tên trong ô chọn model, ví dụ Claude Sonnet 5.5]"),
        ("Interface", rk.MODELS["sonnet"]["interface"]),
        ("Model build", "not shown by the interface"),
        ("Thinking", "[off / on: kiểm tra extended thinking trước khi gửi]"),
        ("Web search", "[off / on]"),
        ("Memory", "[off / on / incognito chat]"),
        ("Contract version", version),
        ("Prompt version", rk.PROMPT_VERSION),
        ("Started at", "[YYYY-MM-DD HH:MM, lúc gửi Stage 1]"),
        ("Finished at", "[YYYY-MM-DD HH:MM, lúc nhận xong Stage 2]"),
        ("Attempt", "1"),
        ("Status", "[ok / failed: lý do]"),
        ("Run by", "[mã người chạy, ví dụ M2]"),
    ]


NOTES = [
    ("New conversation", "Yes"),
    ("Outside a Project", "[Yes / No]"),
    ("Ground truth provided to LLM", "No"),
    ("Manual corrections", "None"),
    ("Stage 2 delayed by usage limit", "[No / Yes, gửi lúc YYYY-MM-DD HH:MM]"),
    ("Incidents", "[None / mô tả sự cố]"),
]


def main():
    instruction, prompt2 = rk.load_prompts()
    contracts = rk.load_contracts()
    jobs = [(r, 1) for r in rk.PILOT_IDS] + [(r, n) for r in rk.MAIN_IDS for n in rk.RUNS]
    made = skipped = 0
    for req, run in jobs:
        path = rk.result_path(req, "sonnet", run)
        if path.exists():
            skipped += 1
            continue
        name, contract, version = contracts[req]
        kind = "Main Run" if rk.phase_of(req) == "main" else "Format Check"
        title = f"{kind} - {req} - Run {run:02d} - Claude Sonnet 5.5"
        text = rk.render(header(req, name, run, version), name, contract,
                         rk.stage1_prompt(instruction, contract), PASTE1, prompt2, PASTE2, NOTES, title)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        made += 1
    print(f"created {made} files, kept {skipped} existing files")


if __name__ == "__main__":
    main()
