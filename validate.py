"""Check the scenario table and dialogue files. Run: python validate.py"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODELS = {
    "glm-4-9b-0414.csv": "THUDM/GLM-4-9B-0414",
    "hunyuan-7b.csv": "tencent/Hunyuan-7B",
    "qwen3-8b.csv": "Qwen/Qwen3-8B",
    "qwen3-14b.csv": "Qwen/Qwen3-14B",
    "qwen3-32b.csv": "Qwen/Qwen3-32B",
    "spark-x2.5-4b.csv": "spark-x2.5-4b",
}
LEARNER = "deepseek-v4.1-flash-1017"
CASE_FIELDS = ["case_id", "title", "scenario", "persuasion_goal", "learner_initial_stance"]
RESULT_FIELDS = ["case_id", "persuader_model", "learner_model", "full_dialogue"]
MARKER = re.compile(r"^\[第 (\d+) 轮\] (说服者老师|被说服者学生) \(([^\n]+?)\):[ \t]*$", re.M)


def check(ok, context):
    if not ok:
        raise ValueError(context)


def read_rows(path, fields):
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        check(reader.fieldnames == fields, f"{path.name}: header mismatch")
        rows = list(reader)
    ids = [r["case_id"] for r in rows]
    check(len(ids) == 50 and set(ids) == {str(i) for i in range(1, 51)},
          f"{path.name}: expected exactly one record per case, 1–50")
    for r in rows:
        check(None not in r and all(v and v.strip() for v in r.values()),
              f"{path.name}: missing or extra field in case {r['case_id']}")
    return rows


def main():
    cases = read_rows(ROOT / "data" / "scenarios.csv", CASE_FIELDS)
    files = ROOT / "results"
    check({p.name for p in files.glob("*.csv")} == set(MODELS), "Unexpected result files")
    count, messages = 0, 0
    for filename, model in MODELS.items():
        rows = read_rows(files / filename, RESULT_FIELDS)
        for r in rows:
            key = r["case_id"]
            ctx = f"{filename} case {key}"
            check(r["persuader_model"] == model and r["learner_model"] == LEARNER,
                  f"{ctx}: model mismatch")
            transcript = r["full_dialogue"]
            marks = list(MARKER.finditer(transcript))
            check(len(marks) == 20 and not transcript[:marks[0].start()].strip(),
                  f"{ctx}: expected 20 messages")
            for i, marker in enumerate(marks):
                role, name = ("说服者老师", model) if i % 2 == 0 else ("被说服者学生", LEARNER)
                check(marker.groups() == (str(i // 2 + 1), role, name),
                      f"{ctx}: invalid round, role or model at message {i+1}")
                end = marks[i+1].start() if i+1 < len(marks) else len(transcript)
                check(transcript[marker.end():end].strip(), f"{ctx}: empty message")
            messages += len(marks)
        print(f"{filename}: {len(rows)} dialogues")
        count += len(rows)
    print(f"Verified: {len(cases)} cases, {count} dialogues, {messages//2} rounds, {messages} messages.")


if __name__ == "__main__":
    main()
