"""Partial fine-tuning on cached FastViT feature maps. Run as python -m backend.finetune_s2."""
import csv
import json
import random
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F
from PIL import Image, ImageEnhance

from .openclip_models import CHECKPOINTS, OpenClipModel, load_encoders
from .train_tips import NAMES, ROOT, load_rows
from .images import prepare_image

MODEL = OpenClipModel.MOBILECLIP_S2
OUT = ROOT / "s2-finetune"
BATCH = 8
SEED = 2026


class Tail(nn.Module):
    def __init__(self, trunk, text):
        super().__init__()
        self.final_conv = trunk.final_conv
        self.projection = trunk.head
        self.classifier = nn.Linear(text.shape[1], len(NAMES), bias=False)
        with torch.no_grad():
            self.classifier.weight.copy_(torch.as_tensor(text))

    def cosine(self, x):
        z = self.projection(self.final_conv(x))
        return F.linear(F.normalize(z), F.normalize(self.classifier.weight))

    def forward(self, x):
        return 50 * self.cosine(x)


def setup():
    model, transform, text, _, _ = load_encoders(MODEL)
    trunk = model.visual.trunk
    frozen = nn.Sequential(trunk.stem, trunk.stages).eval().requires_grad_(False)
    # Keep batch norm statistics fixed for small batches. Affine parameters still learn.
    tail = Tail(trunk, text).eval().requires_grad_(True)
    return frozen, tail, transform


@torch.no_grad()
def cache(rows, split, frozen, transform):
    items = [r for r in rows if r["split"] == split]
    rng = random.Random(SEED)
    xs, ys, batch = [], [], []
    for row in items:
        image = prepare_image(ROOT / row["image"], size=(256, 256), corner_padding=True, auto_crop=True)
        views = [image]
        if split == "train":
            rotated = image.rotate(rng.uniform(-18, 18), resample=Image.Resampling.BILINEAR,
                                   fillcolor=image.getpixel((0, 0)))
            views.append(ImageEnhance.Brightness(rotated).enhance(rng.uniform(.75, 1.2)))
        for view in views:
            batch.append(transform(view))
            ys.append(NAMES.index(row["connector"]))
            if len(batch) == BATCH:
                xs.append(frozen(torch.stack(batch)))
                batch.clear()
    if batch:
        xs.append(frozen(torch.stack(batch)))
    print(split, len(items), "images,", len(ys), "views", flush=True)
    return torch.cat(xs), torch.tensor(ys)


@torch.no_grad()
def evaluate(tail, dataset):
    x, y = dataset
    logits = torch.cat([tail(batch) for batch in x.split(BATCH)])
    pred = logits.argmax(1)
    return {"loss": F.cross_entropy(logits, y).item(), "accuracy": (pred == y).float().mean().item(),
            "correct": int((pred == y).sum()), "total": len(y)}, pred


def main():
    torch.manual_seed(SEED)
    rows = load_rows(s2=True)
    OUT.mkdir(exist_ok=True)
    frozen, tail, transform = setup()
    x, y = cache(rows, "train", frozen, transform)
    val = cache(rows, "validation", frozen, transform)
    initial = {k: v.detach().clone() for k,v in tail.named_parameters()}
    optimizer = torch.optim.AdamW([
        {"params": tail.final_conv.parameters(), "lr": 1e-5},
        {"params": tail.projection.parameters(), "lr": 1e-5},
        {"params": tail.classifier.parameters(), "lr": 1e-4}], weight_decay=.01)
    weights = torch.bincount(y, minlength=len(NAMES)).float().reciprocal()
    baseline, _ = evaluate(tail, val)
    print("validation before tuning", baseline, flush=True)
    best, stale = float("inf"), 0
    checkpoint = OUT / "best.pt"
    with (OUT / "history.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["epoch","train_loss","train_accuracy","val_loss","val_accuracy"])
        for epoch in range(1, 31):
            for idx in torch.randperm(len(y)).split(BATCH):
                optimizer.zero_grad(set_to_none=True)
                loss = F.cross_entropy(tail(x[idx]), y[idx], weight=weights)
                if not torch.isfinite(loss):
                    raise ValueError("Non-finite loss")
                loss.backward()
                optimizer.step()
            train, _ = evaluate(tail, (x,y))
            valid, _ = evaluate(tail, val)
            writer.writerow([epoch,train["loss"],train["accuracy"],valid["loss"],valid["accuracy"]])
            f.flush()
            print(epoch, "validation", valid, flush=True)
            if valid["loss"] < best:
                best, stale = valid["loss"], 0
                torch.save(dict(state=tail.state_dict(), epoch=epoch, names=NAMES,
                                revision=CHECKPOINTS[MODEL].revision, validation=valid), checkpoint)
            else:
                stale += 1
                if stale >= 5:
                    break

    saved = torch.load(checkpoint, map_location="cpu", weights_only=True)
    tail.load_state_dict(saved["state"])
    changes = {k: float((v.detach() - initial[k]).abs().max()) for k,v in tail.named_parameters()}
    assert any(v > 0 for k,v in changes.items() if k.startswith("final_conv"))
    assert all(p.grad is None for p in frozen.parameters())
    test = cache(rows, "test", frozen, transform)
    score, pred = evaluate(tail, test)
    with (OUT / "predictions.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["image","actual","prediction"])
        for row, index in zip((r for r in rows if r["split"] == "test"), pred.tolist(), strict=True):
            writer.writerow([row["image"],row["connector"],NAMES[index]])
    summary = dict(seed=SEED, torch=str(torch.__version__), device="cpu", best_epoch=saved["epoch"],
                   epochs=epoch, validation_before=baseline, validation_after=saved["validation"],
                   trainable=sum(p.numel() for p in tail.parameters()), frozen=sum(p.numel() for p in frozen.parameters()),
                   test=score, max_weight_changes=changes)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    print("best epoch", saved["epoch"], "closed-set test", score)


if __name__ == "__main__":
    main()
