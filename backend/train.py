import argparse
import csv
from collections import Counter
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from .connectors import ATTRIBUTE_LABELS, CONNECTOR_CLASSES, RULES, ModelId, summarize
from .images import prepare_image
from .models import IMAGE_SIZE, build_model, model_path


def read_manifest(path: Path, *, require_attributes: bool = True):
    splits = {"train": [], "validation": [], "test": []}
    cable_splits = {}
    image_paths = set()
    required = {"image", "cable_id", "split", "connector", *ATTRIBUTE_LABELS}

    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if missing := required.difference(reader.fieldnames or []):
            raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
        for row in reader:
            image, cable, split, connector = (
                (row[key] or "").strip() for key in ("image", "cable_id", "split", "connector")
            )
            if not image or not cable or split not in splits or connector not in RULES:
                raise ValueError(f"Row {reader.line_num}: invalid image, cable_id, split, or connector")
            if cable_splits.setdefault(cable, split) != split:
                raise ValueError(f"Row {reader.line_num}: cable {cable!r} appears in more than one split")
            image_path = (path.parent / image).resolve()
            if image_path in image_paths or not image_path.is_file():
                raise ValueError(f"Row {reader.line_num}: image path is missing or duplicated")
            image_paths.add(image_path)
            labels = [(row[key] or "").strip() for key in ATTRIBUTE_LABELS]
            if any(label not in {"", "0", "1"} for label in labels):
                raise ValueError(f"Row {reader.line_num}: attribute labels must be blank, 0, or 1")
            splits[split].append((image_path, connector, [int(label) if label else -1 for label in labels]))
    if not splits["train"] or not splits["test"]:
        raise ValueError("Both train and test splits need images")
    if require_attributes and not any(label >= 0 for _, _, labels in splits["train"] for label in labels):
        raise ValueError("The train split needs observable attribute labels")
    return splits


def dataset(rows, batch_size: int, shuffle: bool, augment: bool = False, *, direct: bool = False):
    import numpy as np
    import tensorflow as tf

    paths = tf.constant([str(path) for path, _, _ in rows])
    if direct:
        labels = tf.constant([CONNECTOR_CLASSES.index(connector) for _, connector, _ in rows], dtype=tf.int32)
    else:
        labels = tf.constant([labels for _, _, labels in rows], dtype=tf.float32)
    examples = tf.data.Dataset.from_tensor_slices((paths, labels))
    if shuffle:
        examples = examples.shuffle(len(rows), seed=42)

    def load(path, labels):
        def read_image(value):
            return np.asarray(prepare_image(Path(value.numpy().decode("utf-8"))), dtype=np.float32)

        image = tf.py_function(read_image, [path], Tout=tf.float32)
        image.set_shape((*IMAGE_SIZE, 3))
        return image, labels

    examples = examples.map(load).batch(batch_size)
    if augment:
        transforms = tf.keras.Sequential([
            tf.keras.layers.RandomFlip("horizontal_and_vertical", seed=42),
            tf.keras.layers.RandomRotation(0.08, fill_mode="constant", seed=43),
            tf.keras.layers.RandomTranslation(0.08, 0.08, fill_mode="constant", seed=44),
            tf.keras.layers.RandomContrast(0.15, seed=45),
        ])
        examples = examples.map(lambda image, labels: (transforms(image, training=True), labels))
    return examples.prefetch(1)


def masked_loss(labels, predictions):
    import tensorflow as tf

    visible = labels >= 0
    truth = tf.where(visible, labels, 0.0)
    losses = tf.keras.backend.binary_crossentropy(truth, predictions)
    return tf.math.divide_no_nan(
        tf.reduce_sum(tf.where(visible, losses, 0.0)),
        tf.reduce_sum(tf.cast(visible, losses.dtype)),
    )


def main():
    parser = argparse.ArgumentParser(description="Train a ConnectorLens model.")
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--model", choices=[item.value for item in ModelId], required=True)
    parser.add_argument("--task", choices=("attributes", "connector"), default="attributes",
                        help="Predict attributes for the rules, or classify the connector directly.")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--augment", action="store_true", help="Vary the orientation, position, and contrast of training images.")
    parser.add_argument("--evaluation-split", choices=("validation", "test"), default="test")
    args = parser.parse_args()
    direct = args.task == "connector"
    if args.epochs < 1 or args.batch_size < 1:
        parser.error("--epochs and --batch-size must be positive")
    try:
        splits = read_manifest(args.manifest, require_attributes=not direct)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if not splits[args.evaluation_split]:
        parser.error(f"The {args.evaluation_split} split needs images")
    if direct:
        missing = set(CONNECTOR_CLASSES) - {connector for _, connector, _ in splits["train"]}
        if missing:
            parser.error(f"Missing training classes: {', '.join(sorted(missing))}")

    import tensorflow as tf

    tf.keras.utils.set_random_seed(42)
    model_id = ModelId(args.model)
    model = build_model(model_id, direct=direct)
    loss = "sparse_categorical_crossentropy" if direct else masked_loss
    model.compile(optimizer="adam", loss=loss)
    training = dataset(splits["train"], args.batch_size, shuffle=True, augment=args.augment, direct=direct)
    validation = splits["validation"]
    validation_set = dataset(validation, args.batch_size, shuffle=False, direct=direct) if validation else None
    callbacks = [tf.keras.callbacks.EarlyStopping(patience=15, restore_best_weights=True)] if validation else []
    history = model.fit(training, validation_data=validation_set, callbacks=callbacks, epochs=args.epochs, shuffle=False)
    if validation:
        best_epoch, best_loss = min(enumerate(history.history["val_loss"], 1), key=lambda item: item[1])
        print(f"Best validation loss: {best_loss:.4f} at epoch {best_epoch}")

    evaluation = splits[args.evaluation_split]
    start = perf_counter()
    predictions = model.predict(dataset(evaluation, args.batch_size, shuffle=False, direct=direct), verbose=0)
    elapsed = perf_counter() - start
    if direct:
        predicted_classes = [CONNECTOR_CLASSES[index] for index in predictions.argmax(axis=1)]
    else:
        predicted_classes = [
            summarize(dict(zip(ATTRIBUTE_LABELS, scores, strict=True))) for scores in predictions
        ]
    correct = sum(predicted == item[1] for predicted, item in zip(predicted_classes, evaluation, strict=True))
    classified = sum(predicted is not None for predicted in predicted_classes)
    label = args.evaluation_split.capitalize()
    print(f"{label} accuracy (abstentions counted as incorrect): {correct}/{len(evaluation)}")
    print(f"{label} coverage: {classified}/{len(evaluation)}")
    print(f"{label} batch duration (preprocessing and inference): {elapsed:.3f} s")
    if direct:
        counts = Counter((item[1], predicted) for item, predicted in zip(evaluation, predicted_classes, strict=True))
        print("Actual \\ Predicted | " + " | ".join(CONNECTOR_CLASSES))
        for connector in CONNECTOR_CLASSES:
            print(connector + " | " + " | ".join(str(counts[connector, predicted]) for predicted in CONNECTOR_CLASSES))

    output = model_path(model_id)
    if direct:
        output = output.parent / "experiments" / f"{model_id.value}-direct.keras"
    output.parent.mkdir(parents=True, exist_ok=True)
    staged = output.with_name(f".{output.stem}-{uuid4().hex}.keras")
    try:
        model.save(staged)
        staged.replace(output)
    finally:
        staged.unlink(missing_ok=True)
    print(f"Model saved to {output}")


if __name__ == "__main__":
    main()
