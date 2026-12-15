import hashlib
from functools import lru_cache
from importlib.util import find_spec
from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile
from threading import Lock
from urllib.request import urlopen

from .models import MODELS_DIR
from .similarity import similarity_result

MODEL_ID = "mobileclip2-s0"
MODEL_NAME = "MobileCLIP2-S0"
IMAGE_SIZE = (256, 256)
WEIGHTS_DIR = MODELS_DIR / MODEL_ID
# Pinned ONNX conversion of Apple's pretrained MobileCLIP2-S0 checkpoint.
WEIGHTS_URL = "https://huggingface.co/felixhrdyn/mobileclip2-s0-onnx/resolve/99ca0cd"
FILES = {
    "vision_model.onnx": "13d20ebfa8a8f63890eb2727fe4dc63009ff970f43e0f7d9d2ed999659f70c8a",
    "text_model_quantized.onnx": "4eac03c0dde9e1ed782b91ce9e50f2819e1f062eed0f19b9d4ca72154026cfee",
    "tokenizer.json": "b556ac8c99757ffb677208af34bc8c6721572114111a6e0aaf5fa69ff0b8d842",
}
CONNECTOR_PROMPTS = {
    "USB-C": (
        "USB-C cable plug",
        "a USB-C (USB Type-C) male charging connector with a rounded reversible oval metal shell",
        ("ทรงรี", "ขอบโค้งมน", "ปลอกทรงสมมาตรสำหรับเสียบกลับด้าน"),
    ),
    "Lightning": (
        "Apple Lightning cable plug",
        "an Apple Lightning male charging connector with a flat exposed strip of gold contacts",
        ("แถบสัมผัสแบน", "หน้าสัมผัสอยู่ด้านนอก", "หน้าสัมผัสสีทอง"),
    ),
    "Micro-USB (Micro-B)": (
        "Micro USB type B cable plug",
        "a Micro-USB Micro-B male charging connector with a small tapered trapezoid metal shell",
        ("ปลอกขนาดเล็ก", "ทรงสี่เหลี่ยมคางหมู", "ขอบสอบเข้า"),
    ),
    "USB-A": (
        "USB type A cable plug",
        "a USB-A USB Type-A male charging connector with a wide rectangular metal shell",
        ("ปลอกกว้าง", "ทรงสี่เหลี่ยมผืนผ้า", "ปลอกโลหะ"),
    ),
    "DC Barrel": (
        "DC Barrel charging cable connector",
        "a DC barrel power plug with a hollow cylindrical metal tube and round opening",
        ("ปลอกโลหะทรงกระบอก", "มีรูกลาง", "ปลายกลม"),
    ),
    "Mini-USB (Mini-B)": (
        "Mini-USB (Mini-B) charging cable connector",
        "a Mini-USB Mini-B cable plug with a thick stepped trapezoidal metal shell",
        ("ปลอกโลหะหนา", "ขอบหยักสองข้าง", "ทรงคางหมู"),
    ),
    "MagSafe 3": (
        "MagSafe 3 charging cable connector",
        "an Apple MacBook MagSafe 3 magnetic charging plug with a wide thin metal head and a row of contacts",
        ("หัวแม่เหล็กแบนกว้าง", "ตัวหัวโลหะ", "หน้าสัมผัสเรียงแถว"),
    ),
    "Apple Watch": (
        "Apple Watch charging cable connector",
        "an Apple Watch magnetic charger with a round white charging puck attached to a cable",
        ("แท่นชาร์จกลม", "ผิวหน้าเรียบโค้งเว้า", "ไม่มีขั้วโลหะโผล่"),
    ),
    "Xiaomi Smart Band": (
        "Xiaomi Smart Band charging cable connector",
        "a Xiaomi Mi Smart Band magnetic charger with two gold pins on a small black oval pad",
        ("หัวแม่เหล็กขนาดเล็ก", "ทรงรี", "ขั้วสัมผัส 2 จุด"),
    ),
    "Garmin": (
        "Garmin charging cable connector",
        "a Garmin watch plug-in charging cable with four contacts in a recessed oblong black plug",
        ("หัวเสียบสำหรับนาฬิกา", "ช่องรีลึก", "ขั้วสัมผัส 4 จุด"),
    ),
    "Philips HQ8505": (
        "Philips HQ8505 charging cable connector",
        "a Philips HQ8505 electric shaver charging cable with a black twin socket connector",
        ("หัวชาร์จเครื่องโกนหนวด", "ช่องเสียบคู่", "ขอบโค้งสองด้าน"),
    ),
}
PROMPTS = tuple(phrase for short, description, _ in CONNECTOR_PROMPTS.values() for phrase in (
    f"a close-up photo of a {short}.", f"a product photo of a {short}.", f"a photo of {description}.",
))
OTHER_PROMPTS = (
    "a photo of food, fruit or a drink", "a photo of a person or an animal",
    "a photograph of scenery, buildings or a room", "a photo of a computer mouse or keyboard",
    "a close-up photo of an HDMI video cable plug", "a close-up of a headphone audio jack plug",
    "a photo of a phone screen", "a photograph of an ordinary household object",
    "an empty blank background", "a photo of an ethernet RJ45 network plug",
)
_load_lock = Lock()


def available() -> bool:
    return (find_spec("onnxruntime") is not None and find_spec("tokenizers") is not None
            and all((WEIGHTS_DIR / name).is_file() for name in FILES))


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_weights():
    WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    for name, digest in FILES.items():
        target = WEIGHTS_DIR / name
        if target.is_file() and sha256(target) == digest:
            continue
        print(f"Downloading {name}", flush=True)
        with NamedTemporaryFile(dir=WEIGHTS_DIR, delete=False) as destination:
            temporary = Path(destination.name)
        try:
            with urlopen(f"{WEIGHTS_URL}/{name}", timeout=45) as source, temporary.open("wb") as destination:
                copyfileobj(source, destination)
            if sha256(temporary) != digest:
                raise ValueError(f"Checksum mismatch for {name}")
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)


def unit_vectors(vectors):
    import numpy as np

    lengths = np.linalg.norm(vectors, axis=-1, keepdims=True)
    if not np.all(np.isfinite(lengths)) or np.any(lengths == 0):
        raise ValueError("Invalid image or text embedding")
    return vectors / lengths


def prompt_prototypes(embeddings):
    prompt_vectors = unit_vectors(embeddings).reshape(len(CONNECTOR_PROMPTS), 3, -1)
    return unit_vectors(prompt_vectors.mean(axis=1)), prompt_vectors


@lru_cache(maxsize=1)
def load_encoders():
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer

    options = ort.SessionOptions()
    options.intra_op_num_threads = 3
    providers = ["CPUExecutionProvider"]
    vision = ort.InferenceSession(str(WEIGHTS_DIR / "vision_model.onnx"), options, providers=providers)
    text = ort.InferenceSession(str(WEIGHTS_DIR / "text_model_quantized.onnx"), options, providers=providers)
    tokenizer = Tokenizer.from_file(str(WEIGHTS_DIR / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=77)
    tokenizer.enable_padding(length=77)
    tokens = np.asarray([item.ids for item in tokenizer.encode_batch(PROMPTS + OTHER_PROMPTS)], dtype=np.int64)
    # Dynamic INT8 quantization uses batch-dependent ranges. Encode prompts
    # individually so adding a prompt does not alter existing text vectors.
    features = np.concatenate([text.run(None, {"input_ids": row[None]})[0] for row in tokens])
    prototypes, prompt_vectors = prompt_prototypes(features[:len(PROMPTS)])
    return vision, prototypes, prompt_vectors, unit_vectors(features[len(PROMPTS):])


TIPS_PATH = Path(__file__).with_name("tips-s0.npz")


def encode_image(image):
    import numpy as np

    with _load_lock:
        vision = load_encoders()[0]
    # MobileCLIP2-S0 uses RGB values in [0, 1] without channel-wise normalization.
    pixels = (np.asarray(image, dtype=np.float32) / 255).transpose(2, 0, 1)[None]
    return unit_vectors(vision.run(None, {"pixel_values": pixels})[0])[0]


@lru_cache(maxsize=1)
def trained_weights():
    import numpy as np

    if not TIPS_PATH.exists():
        return None
    with np.load(TIPS_PATH, allow_pickle=False) as data:
        if data["names"].tolist() != list(CONNECTOR_PROMPTS):
            raise ValueError("Retrain tips-s0.npz for the current connector list")
        return data["weights"], float(data["ratio"])


def classify(image):
    vector = encode_image(image)
    _, prototypes, prompt_vectors, others = load_encoders()
    trained = trained_weights()
    weights, ratio = trained if trained is not None else (prototypes, 0.)
    result = prompt_result(vector, weights, prompt_vectors, others)
    result["decision"]["image_weight"] = ratio
    return result


def ranked_result(class_scores, vector, prompt_vectors, others):
    scores = dict(zip(CONNECTOR_PROMPTS, map(float, class_scores), strict=True))
    result = similarity_result(scores, 0.20, 0.008)
    # Compare text with text, before any contribution from training photos.
    text_best = float((unit_vectors(prompt_vectors.mean(axis=1)) @ vector).max())
    other_best = float((others @ vector).max())
    result["decision"].update(text_score=text_best, other_score=other_best)
    if other_best >= text_best:
        result["connector"] = None
        result["rejection"] = "unknown"
    return result


def prompt_result(vector, prototypes, prompt_vectors, others):
    class_scores = prototypes @ vector
    result = ranked_result(class_scores, vector, prompt_vectors, others)

    best_index = int(class_scores.argmax())
    best_connector = result["similarities"][0]["connector"]
    _, _, shape_labels = CONNECTOR_PROMPTS[best_connector]
    label_groups = (("ภาพหัวเสียบระยะใกล้",), ("ภาพถ่ายผลิตภัณฑ์",), shape_labels)
    result["prompt_matches"] = [
        {"labels": labels, "score": float(score)}
        for labels, score in zip(label_groups, prompt_vectors[best_index] @ vector, strict=True)
    ]
    return result


if __name__ == "__main__":
    download_weights()
