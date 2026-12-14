import csv
import os
from enum import Enum
from functools import lru_cache
from importlib.util import find_spec
from pathlib import Path
from threading import Lock

from .connectors import CONNECTOR_CLASSES
from .images import prepare_image
from .models import IMAGE_SIZE


class SimilarityModel(str, Enum):
    MOBILE_NET = "mobilenet-v3-small-imagenet"
    EFFICIENT_NET = "efficientnet-b0-imagenet"


SIMILARITY_MODELS = {
    SimilarityModel.MOBILE_NET: "MobileNetV3Small",
    SimilarityModel.EFFICIENT_NET: "EfficientNet-B0",
}
THRESHOLDS = {
    SimilarityModel.MOBILE_NET: (0.55, 0.04),
    SimilarityModel.EFFICIENT_NET: (0.55, 0.04),
}
REFERENCE_MANIFEST = Path(os.environ.get(
    "CONNECTORLENS_REFERENCE_MANIFEST", Path(__file__).resolve().parents[1] / "dataset" / "labels.csv"
))
_load_lock = Lock()


def reference_images():
    with REFERENCE_MANIFEST.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not {"split", "connector", "image"}.issubset(reader.fieldnames or []):
            raise ValueError("Expected split, connector and image columns")
        references = {connector: [] for connector in CONNECTOR_CLASSES}
        for row in reader:
            if row["split"] != "train":
                continue
            connector, image = row["connector"], row["image"]
            if connector not in references or not image:
                raise ValueError(f"Invalid reference on line {reader.line_num}")
            path = REFERENCE_MANIFEST.parent / image
            if not path.is_file():
                raise ValueError(f"Missing reference image: {path}")
            references[connector].append(path)
    if not all(references.values()):
        raise ValueError("Each connector class needs at least one reference image")
    return references


def references_available() -> bool:
    if find_spec("tensorflow") is None:
        return False
    try:
        reference_images()
    except (OSError, ValueError):
        return False
    return True


def embeddings(model, images):
    import numpy as np

    batch = np.asarray(images, dtype=np.float32)
    vectors = model(batch, training=False).numpy()
    lengths = np.linalg.norm(vectors, axis=1, keepdims=True)
    if not np.all(np.isfinite(lengths)) or np.any(lengths == 0):
        raise ValueError("Invalid image embedding")
    return vectors / lengths


@lru_cache(maxsize=len(SimilarityModel))
def load_reference_index(model_id: SimilarityModel):
    from tensorflow import keras

    references = reference_images()
    application = (keras.applications.MobileNetV3Small if model_id == SimilarityModel.MOBILE_NET
                   else keras.applications.EfficientNetB0)
    model = application(input_shape=(*IMAGE_SIZE, 3), weights="imagenet", include_top=False, pooling="avg")
    model.trainable = False
    index = {
        connector: embeddings(model, [prepare_image(path) for path in paths])
        for connector, paths in references.items()
    }
    return model, index


def classify(model_id: SimilarityModel, image):
    with _load_lock:
        model, index = load_reference_index(model_id)
    vector = embeddings(model, [image])[0]
    scores = {connector: float((vectors @ vector).max()) for connector, vectors in index.items()}
    return similarity_result(scores, *THRESHOLDS[model_id])


def similarity_result(scores: dict[str, float], minimum: float, margin: float):
    ranked = sorted(
        ({"connector": connector, "score": max(-1.0, min(1.0, score))}
         for connector, score in scores.items()),
        key=lambda item: item["score"], reverse=True,
    )
    best, second = ranked[:2]
    gap = best["score"] - second["score"]
    return {
        "connector": best["connector"] if best["score"] >= minimum and gap >= margin else None,
        "similarities": ranked,
        "decision": {"minimum_score": minimum, "minimum_margin": margin, "margin": gap},
    }
