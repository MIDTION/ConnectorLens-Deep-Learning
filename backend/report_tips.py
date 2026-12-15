"""Create an offline, interactive model comparison from benchmark CSVs."""
import csv
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "dataset" / "evaluation"


def read(name):
    with (OUT / (name + ".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def main():
    summary = read("summary")
    outputs = {mid: read(mid) for mid in dict.fromkeys(row["model"] for row in summary)}
    template = Path(__file__).with_name("report_tips.html").read_text(encoding="utf8")
    data = json.dumps([summary, outputs], ensure_ascii=False).replace("<", r"\u003c")
    (OUT / "report.html").write_text(template.replace("/*RESULTS*/", data), encoding="utf8")


if __name__ == "__main__":
    main()
