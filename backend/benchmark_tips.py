"""Run the same upload preprocessing and inference used by FastAPI, without logging."""
import csv
import json
import sys
from collections import Counter
from time import perf_counter

from fastapi import UploadFile

from .main import analyze_image
from .openclip_models import OpenClipModel
from .train_tips import NAMES, ROOT, load_rows

OUT = ROOT / "evaluation"
UNKNOWN = "Unknown"


def cases():
    for row in load_rows():
        if row["split"] == "test":
            yield "test", row["image"], row["connector"]
    folder = ROOT / "phone-benchmark"
    for row in json.loads((folder / "manifest.json").read_text(encoding="utf8")):
        yield "camera", "phone-benchmark/" + row["image"], row["connector"]
    for row in json.loads((ROOT / "commons-credits.json").read_text(encoding="utf8")):
        if row["connector"] == UNKNOWN:
            yield "other", row["image"], UNKNOWN


def write_csv(path, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def run(model_id):
    model = model_id if model_id == "mobileclip2-s0" else OpenClipModel(model_id)
    results = []
    for group, image, actual in cases():
        path = ROOT / image
        with path.open("rb") as f:
            start = perf_counter()
            result = analyze_image(model, UploadFile(f, size=path.stat().st_size), None, 0)
            elapsed = perf_counter() - start
        prediction = result["connector"] or UNKNOWN
        reason = result.get("rejection", "threshold" if prediction == UNKNOWN else "")
        results.append([group, image, actual, prediction, reason, bool(result.get("auto_crop")), round(elapsed, 3)])
    write_csv(OUT / f"{model_id}.csv", [["set","image","actual","prediction","rejection","cropped","seconds"], *results])
    summary = []
    for group in ("test","camera","other"):
        counts = Counter((r[2], r[3]) for r in results if r[0] == group)
        names = [*NAMES, UNKNOWN]
        matrix = [[name, *[counts[name, pred] for pred in names]] for name in names]
        write_csv(OUT / f"{model_id}-{group}-matrix.csv", [["actual/predicted", *names], *matrix])
        metrics = []
        for name in names:
            support = sum(counts[name, pred] for pred in names)
            if not support:
                continue
            tp = counts[name, name]
            predicted = sum(counts[a, name] for a in names)
            metrics.append([name, support, tp/max(1,predicted), tp/support, 2*tp/(support+predicted)])
        write_csv(OUT / f"{model_id}-{group}-metrics.csv", [["class","support","precision","recall","f1"], *metrics])
        n = sum(counts.values())
        correct = sum(counts[name,name] for name in names)
        abstain = sum(counts[name,UNKNOWN] for name in NAMES)
        summary.append([model_id,group,n,correct,n-correct-abstain,abstain,round(correct/n,4),
                        *[round(sum(r[i] for r in metrics)/len(metrics),4) for i in (2,3,4)]])
        print(summary[-1],flush=True)
    return summary


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rows = [["model","set","total","correct","wrong","abstain_known","accuracy","macro_precision","macro_recall","macro_f1"]]
    for mid in sys.argv[1:] or ["mobileclip2-s0", *[m.value for m in OpenClipModel]]:
        rows.extend(run(mid))
    if len(sys.argv) > 1 and (OUT / "summary.csv").exists():
        with (OUT / "summary.csv").open(encoding="utf8") as source:
            old = list(csv.reader(source))[1:]
        rows.extend(row for row in old if row[0] not in sys.argv[1:])
    write_csv(OUT / "summary.csv", rows)
