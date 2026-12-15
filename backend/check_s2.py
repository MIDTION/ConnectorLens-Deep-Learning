"""Verify a saved S2 tail in a fresh process and compare forced top-1 predictions."""
import csv
import json

import torch
from .finetune_s2 import MODEL, OUT, cache, evaluate, setup
from .openclip_models import CHECKPOINTS
from .train_tips import NAMES, load_rows


def main():
    saved = torch.load(OUT / "best.pt", map_location="cpu", weights_only=True)
    if saved["names"] != NAMES or saved["revision"] != CHECKPOINTS[MODEL].revision:
        raise ValueError("Model or class list mismatch")
    rows = load_rows(s2=True)
    frozen, tail, transform = setup()
    test = cache(rows, "test", frozen, transform)
    baseline, before = evaluate(tail, test)
    tail.load_state_dict(saved["state"])
    tuned, after = evaluate(tail, test)
    with (OUT / "predictions.csv").open(encoding="utf8") as f:
        recorded = list(csv.DictReader(f))
    if [NAMES[i] for i in after.tolist()] != [r["prediction"] for r in recorded]:
        raise ValueError("Reloaded predictions differ")
    report = {"original_top1": baseline, "tuned_top1": tuned,
              "corrected": int(((before != test[1]) & (after == test[1])).sum()),
              "regressed": int(((before == test[1]) & (after != test[1])).sum())}
    (OUT / "verification.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(report)


if __name__ == "__main__":
    main()
