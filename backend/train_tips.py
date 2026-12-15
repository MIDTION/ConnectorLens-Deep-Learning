"""Fit and evaluate a classifier on frozen MobileCLIP2-S0 embeddings."""
import csv
import hashlib
from collections import defaultdict
from pathlib import Path
from functools import lru_cache

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

from . import mobileclip as clip
from .images import prepare_image

ROOT = Path(__file__).resolve().parents[1] / "dataset"
NAMES = list(clip.CONNECTOR_PROMPTS)


def load_rows(*, s2=False):
    with (ROOT / "labels-11.csv").open(encoding="utf8", newline="") as source:
        rows = list(csv.DictReader(source))
    if s2:
        with (ROOT / "s2-extra.csv").open(encoding="utf8", newline="") as source:
            extra = list(csv.DictReader(source))
        if any(r["split"] != "train" or r["connector"] not in NAMES for r in extra):
            raise ValueError("Invalid S2 training supplement")
        rows.extend(extra)
    groups = {}
    hashes = set()
    for row in rows:
        digest = hashlib.sha256((ROOT / row["image"]).read_bytes()).hexdigest()
        if digest != row["sha256"] or digest in hashes:
            raise ValueError(f"Duplicate or changed image: {row['image']}")
        hashes.add(digest)
        if groups.setdefault(row["cable_id"], row["split"]) != row["split"]:
            raise ValueError("Cable appears in multiple splits")
    return rows


def prepare_training(rows):
    """Use balanced, deterministic views. Never augment evaluation data."""
    by_class = defaultdict(list)
    for row in rows:
        if row["split"] == "train":
            by_class[row["connector"]].append(row)
    rng = np.random.default_rng(2026)
    for name in NAMES:
        sources = by_class[name]
        for i in range(max(500, len(sources))):
            row = sources[i % len(sources)]
            image = prepare_image(ROOT / row["image"], size=clip.IMAGE_SIZE, corner_padding=True, auto_crop=True)
            if i >= len(sources):
                image = image.rotate(rng.uniform(-22, 22), resample=Image.Resampling.BILINEAR,
                                     fillcolor=image.getpixel((0, 0)))
                image = ImageEnhance.Contrast(image).enhance(rng.uniform(.8, 1.2))
                image = ImageEnhance.Brightness(image).enhance(rng.uniform(.72, 1.17))
                if rng.random() < .35:
                    image = image.filter(ImageFilter.GaussianBlur(rng.uniform(.3, 1.3)))
                shear = rng.uniform(-.12, .12)
                image = image.transform(image.size, Image.Transform.AFFINE,
                                        (1, shear, -128*shear, 0, 1, 0),
                                        resample=Image.Resampling.BILINEAR, fillcolor=image.getpixel((0, 0)))
                # Vary illumination across the frame without changing the connector shape.
                gain = np.linspace(rng.uniform(.65, 1), 1, image.width)
                if rng.random() < .5:
                    gain = gain[::-1]
                image = Image.fromarray((np.asarray(image) * gain[None, :, None]).astype(np.uint8))
            yield name, image


@lru_cache(maxsize=512)
def evaluation_vector(path):
    return clip.encode_image(prepare_image(path, size=clip.IMAGE_SIZE, corner_padding=True, auto_crop=True))


def evaluate(rows, split, weights):
    results = []
    for row in rows:
        if row["split"] != split:
            continue
        vector = evaluation_vector(ROOT / row["image"])
        _, _, prompts, others = clip.load_encoders()
        prediction = clip.prompt_result(vector, weights, prompts, others)["connector"] or ""
        results.append([row["image"], row["connector"], prediction])
    return results


def balanced_score(results):
    return np.mean([np.mean([pred == name for _, actual, pred in results if actual == name])
                    for name in NAMES])


def main():
    rows = load_rows()
    vectors = defaultdict(list)
    for name, image in prepare_training(rows):
        vectors[name].append(clip.encode_image(image))
        if len(vectors[name]) == 500:
            print(name, len(vectors[name]), flush=True)
    centers = clip.unit_vectors(np.stack([np.mean(vectors[name], axis=0) for name in NAMES]))
    text = clip.load_encoders()[1]
    best_score = -1
    for ratio in (0, .1, .2, .35, .5):
        weights = (1 - ratio) * text + ratio * centers
        score = balanced_score(evaluate(rows, "validation", weights))
        print("validation", ratio, round(score, 3))
        if score > best_score:
            best_score, best, selected = score, weights, ratio
    baseline = evaluate(rows, "test", text)
    test = evaluate(rows, "test", best)
    with (ROOT / "tips-results.csv").open("w", encoding="utf8", newline="") as report:
        writer = csv.writer(report, lineterminator="\n")
        writer.writerow(["image", "actual", "zero_shot", "selected"])
        for original, adapted in zip(baseline, test, strict=True):
            writer.writerow([*original, adapted[-1]])
    print("selected", selected, "test", sum(a == b for _, a, b in test), len(test))
    np.savez(clip.TIPS_PATH, names=NAMES, ratio=selected, weights=best)


if __name__ == "__main__":
    main()
