from enum import Enum
from functools import lru_cache
from importlib.util import find_spec
from threading import Lock
from typing import NamedTuple

from .mobileclip import PROMPTS, prompt_prototypes, prompt_result, unit_vectors
from .models import MODELS_DIR


class OpenClipModel(str, Enum):
    MOBILECLIP_S2 = "mobileclip2-s2"
    CONVNEXT_LARGE = "openclip-convnext-large-320"


class Checkpoint(NamedTuple):
    name: str
    size: int
    repository: str
    revision: str


MODEL_FILES = ("open_clip_config.json", "open_clip_model.safetensors")
CHECKPOINTS = {
    OpenClipModel.MOBILECLIP_S2: Checkpoint(
        "MobileCLIP2-S2", 256, "timm/MobileCLIP2-S2-OpenCLIP", "ac6b37c8fc40b62b623d09ed228a6f0c9bc29fe6",
    ),
    OpenClipModel.CONVNEXT_LARGE: Checkpoint(
        "OpenCLIP ConvNeXt-Large 320", 320, "laion/CLIP-convnext_large_d_320.laion2B-s29B-b131K-ft-soup",
        "654d0f80ff73c58e7281a3ca7dc425589049e2e1",
    ),
}
_load_lock = Lock()


def available(model_id: OpenClipModel) -> bool:
    if find_spec("open_clip") is None:
        return False
    directory = MODELS_DIR / model_id.value
    return all((directory / name).is_file() for name in MODEL_FILES)


@lru_cache(maxsize=len(CHECKPOINTS))
def load_encoders(model_id: OpenClipModel):
    import open_clip
    import torch

    torch.set_num_threads(min(4, torch.get_num_threads()))
    directory = (MODELS_DIR / model_id.value).resolve()
    local_model = f"local-dir:{directory}"
    model, preprocess = open_clip.create_model_from_pretrained(local_model, device="cpu")
    model.eval()
    # Apple's OpenCLIP inference uses the S2 tokenizer with zero padding.
    # The Hub tokenizer config pads with EOS, which distorts these text embeddings.
    tokenizer_model = "MobileCLIP2-S2" if model_id == OpenClipModel.MOBILECLIP_S2 else local_model
    tokens = open_clip.get_tokenizer(tokenizer_model)(list(PROMPTS))
    with torch.inference_mode():
        features = model.encode_text(tokens).numpy()
    prototypes, prompt_vectors = prompt_prototypes(features)
    return model, preprocess, prototypes, prompt_vectors


def classify(model_id: OpenClipModel, image):
    import torch

    with _load_lock:
        model, preprocess, prototypes, prompt_vectors = load_encoders(model_id)
    with torch.inference_mode():
        embedding = model.encode_image(preprocess(image).unsqueeze(0)).numpy()
    return prompt_result(unit_vectors(embedding)[0], prototypes, prompt_vectors)


def download_weights(model_ids):
    from huggingface_hub import snapshot_download

    for model_id in model_ids:
        checkpoint = CHECKPOINTS[model_id]
        snapshot_download(
            repo_id=checkpoint.repository,
            revision=checkpoint.revision,
            allow_patterns=list(MODEL_FILES),
            local_dir=MODELS_DIR / model_id.value,
        )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Download pretrained OpenCLIP checkpoints for ConnectorLens.")
    parser.add_argument("models", nargs="*", type=OpenClipModel, metavar="MODEL")
    args = parser.parse_args()
    download_weights(args.models or list(OpenClipModel))
