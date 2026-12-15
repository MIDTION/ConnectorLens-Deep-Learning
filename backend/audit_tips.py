"""Find identical images and visually similar pairs for manual review."""
from collections import Counter
import hashlib
from itertools import combinations

import numpy as np
from PIL import Image, ImageOps

from .benchmark_tips import cases
from .train_tips import ROOT, load_rows


def inspect():
    rows = load_rows(s2=True)
    images = [(r["image"], r["split"]) for r in rows]
    images.extend((p, group) for group, p, _ in cases() if group != "test")
    digests = set()
    thumbs = []
    for path, split in images:
        digest = hashlib.sha256((ROOT/path).read_bytes()).digest()
        if digest in digests:
            raise ValueError(f"Duplicate file {path}")
        digests.add(digest)
        with Image.open(ROOT/path) as im:
            gray = ImageOps.exif_transpose(im).convert("L").resize((48,48))
            a = np.asarray(gray, dtype=np.float32)
            a = a - a.mean()
            thumbs.append(a / max(1., np.linalg.norm(a)))
    # Normalized correlation also catches copies with different brightness.
    matrix = np.stack(thumbs).reshape(len(images), -1)
    similarities = matrix @ matrix.T
    print(Counter(split for _, split in images))
    for i,j in combinations(range(len(images)), 2):
        if similarities[i,j] >= .95:
            print(round(float(similarities[i,j]),3), *images[i], *images[j])


if __name__ == "__main__":
    inspect()
