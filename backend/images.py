from math import ceil

from PIL import Image, ImageOps

from .models import IMAGE_SIZE

SUPPORTED_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_IMAGE_PIXELS = 24_000_000


def prepare_image(
    source,
    crop: tuple[float, float, float, float] | None = None,
    rotation: int = 0,
    *,
    size: tuple[int, int] = IMAGE_SIZE,
    corner_padding: bool = False,
) -> Image.Image:
    with Image.open(source, formats=sorted(SUPPORTED_FORMATS)) as image:
        if image.width * image.height > MAX_IMAGE_PIXELS:
            raise ValueError("Image resolution exceeds 24 megapixels")
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError("Expected a single frame")
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        if crop is not None:
            left, top, right, bottom = crop
            rgb = rgb.crop((int(left * rgb.width), int(top * rgb.height),
                            ceil(right * rgb.width), ceil(bottom * rgb.height)))
        if rotation:
            rgb = rgb.rotate(rotation, expand=True)
        padding = rgb.getpixel((0, 0)) if corner_padding else None
        return ImageOps.pad(rgb, size, method=Image.Resampling.BILINEAR, color=padding)
