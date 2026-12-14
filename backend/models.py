import os
from functools import lru_cache
from pathlib import Path

from .connectors import ATTRIBUTE_LABELS, CONNECTOR_CLASSES, ModelId

IMAGE_SIZE = (224, 224)
MODELS_DIR = Path(os.environ.get("CONNECTORLENS_MODELS_DIR", Path(__file__).parent / "weights"))


def model_path(model_id: ModelId) -> Path:
    return MODELS_DIR / f"{model_id.value}.keras"


def build_model(model_id: ModelId, *, direct: bool = False):
    from tensorflow import keras

    inputs = keras.Input(shape=(*IMAGE_SIZE, 3))
    if model_id == ModelId.SIMPLE_CNN:
        features = keras.layers.Resizing(112, 112)(inputs)
        features = keras.layers.Rescaling(1 / 255)(features)
        for filters in (24, 48, 64):
            features = keras.layers.Conv2D(filters, 3, padding="same", activation="relu")(features)
            features = keras.layers.MaxPooling2D()(features)
        # Keep a grid of local features so the classifier can use the outline of the plug.
        features = keras.layers.AveragePooling2D(pool_size=3)(features)
        features = keras.layers.Flatten()(features)
        features = keras.layers.Dense(96, activation="relu")(features)
    else:
        backbone = keras.applications.MobileNetV3Small(
            input_shape=(*IMAGE_SIZE, 3),
            include_top=False,
            include_preprocessing=True,
            weights="imagenet",
        )
        backbone.trainable = False
        features = backbone(inputs, training=False)
        features = keras.layers.GlobalAveragePooling2D()(features)
    features = keras.layers.Dropout(0.2)(features)
    if direct:
        outputs = keras.layers.Dense(len(CONNECTOR_CLASSES), activation="softmax")(features)
        name = f"{model_id.value}-direct"
    else:
        outputs = keras.layers.Dense(len(ATTRIBUTE_LABELS), activation="sigmoid")(features)
        name = model_id.value
    return keras.Model(inputs, outputs, name=name)


@lru_cache(maxsize=len(ModelId))
def load_model(path: Path, modified_ns: int):
    from tensorflow import keras

    model = keras.models.load_model(path, compile=False)
    if model.input_shape[1:] != (*IMAGE_SIZE, 3) or model.output_shape[1:] != (
        len(ATTRIBUTE_LABELS),
    ):
        raise ValueError("Unexpected model input or output shape")
    return model


def predict(path: Path, image) -> dict[str, float]:
    import numpy as np

    model = load_model(path, path.stat().st_mtime_ns)
    batch = np.asarray(image, dtype=np.float32)[None, ...]
    scores = model(batch, training=False).numpy()[0]
    if not np.all(np.isfinite(scores)) or np.any(scores < 0) or np.any(scores > 1):
        raise ValueError("Expected finite sigmoid outputs")
    return dict(zip(ATTRIBUTE_LABELS, map(float, scores), strict=True))
