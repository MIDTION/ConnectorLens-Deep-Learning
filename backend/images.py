from math import ceil

from PIL import Image, ImageOps

from .models import IMAGE_SIZE

SUPPORTED_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_IMAGE_PIXELS = 24_000_000


def foreground_box(image):
    """Trim uniform borders only when a distinct foreground is present."""
    import numpy as np

    preview = image.copy()
    preview.thumbnail((320, 320))
    w, h = preview.size
    if min(w, h) < 48:
        return None
    data = np.asarray(preview, dtype=np.int16)
    edges = np.concatenate((data[0], data[-1], data[:, 0], data[:, -1]))
    background = np.median(edges, axis=0)
    if np.mean(np.max(abs(edges - background), axis=1) < 22) < .86:
        return None
    y, x = np.where(np.max(abs(data - background), axis=2) > 35)
    if len(x) < .006 * w * h:
        return None
    left, right = np.quantile(x, [.002, .998]) / w
    top, bottom = np.quantile(y, [.002, .998]) / h
    if (right-left)*(bottom-top) > .62:
        return None
    return tuple(float(v) for v in np.clip([left-.06, top-.06, right+.06, bottom+.06], 0, 1))


def prepare_image(
    source,
    crop: tuple[float, float, float, float] | None = None,
    rotation: int = 0,
    *,
    size: tuple[int, int] = IMAGE_SIZE,
    corner_padding: bool = False,
    auto_crop: bool = False,
) -> Image.Image:
    with Image.open(source, formats=sorted(SUPPORTED_FORMATS)) as image:
        if image.width * image.height > MAX_IMAGE_PIXELS:
            raise ValueError("Image resolution exceeds 24 megapixels")
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError("Expected a single frame")
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        detected = foreground_box(rgb) if auto_crop and crop is None else None
        crop = crop or detected
        if crop is not None:
            left, top, right, bottom = crop
            rgb = rgb.crop((int(left * rgb.width), int(top * rgb.height),
                            ceil(right * rgb.width), ceil(bottom * rgb.height)))
        if rotation:
            rgb = rgb.rotate(rotation, expand=True)
        padding = rgb.getpixel((0, 0)) if corner_padding else None
        result = ImageOps.pad(rgb, size, method=Image.Resampling.BILINEAR, color=padding)
        if detected:
            result.info["auto_crop"] = detected
        return result
