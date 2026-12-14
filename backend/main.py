import json
import logging
from time import perf_counter
from typing import Literal

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from PIL import Image

from . import mobileclip, openclip_models
from .analysis_log import AnalysisLogUnavailable, read_analysis_logs, record_analysis
from .connectors import ATTRIBUTE_LABELS, MODEL_NAMES, PRESENT_THRESHOLD, ModelId, summarize
from .images import prepare_image
from .models import model_path, predict
from .openclip_models import CHECKPOINTS, OpenClipModel
from .similarity import SIMILARITY_MODELS, SimilarityModel, classify, references_available

app = FastAPI(title="ConnectorLens API")
logger = logging.getLogger(__name__)
MAX_BYTES = 8 * 1024 * 1024
AnalysisModel = Literal["mobileclip2-s0"] | OpenClipModel | SimilarityModel | ModelId


@app.get("/logs")
def list_analysis_logs(before: int | None = Query(default=None, ge=1, le=2**64 - 1)):
    try:
        return read_analysis_logs(before)
    except AnalysisLogUnavailable:
        raise HTTPException(status_code=503, detail="Analysis logs are unavailable") from None


@app.get("/models")
def list_models():
    ready = references_available()
    return [{"id": mobileclip.MODEL_ID, "name": mobileclip.MODEL_NAME, "ready": mobileclip.available()}] + [
        {"id": model_id.value, "name": checkpoint.name, "ready": openclip_models.available(model_id)}
        for model_id, checkpoint in CHECKPOINTS.items()
    ] + [
        {"id": model_id.value, "name": name, "ready": ready}
        for model_id, name in SIMILARITY_MODELS.items()
    ] + [
        {"id": model_id.value, "name": name, "ready": model_path(model_id).is_file()}
        for model_id, name in MODEL_NAMES.items()
    ]


@app.post("/analyze")
def analyze(
    model: AnalysisModel = Form(),
    image: UploadFile = File(),
    crop: str | None = Form(None),
    rotation: Literal["0", "90", "180", "270"] = Form("0"),
):
    started = perf_counter()
    status = 500
    result = None
    try:
        result = analyze_image(model, image, crop, int(rotation))
    except HTTPException as error:
        status = error.status_code
        raise
    else:
        status = 200
        return result
    finally:
        model_id = model if model == mobileclip.MODEL_ID else model.value
        record_analysis(model_id, status, round((perf_counter() - started) * 1000), result)


def analyze_image(model: AnalysisModel, image: UploadFile, crop: str | None, rotation: int):
    if image.size is not None and image.size > MAX_BYTES:
        raise HTTPException(413, "ไฟล์ภาพต้องมีขนาดไม่เกิน 8 MB")
    region = None
    if crop is not None:
        try:
            values = json.loads(crop)
            if not isinstance(values, list) or len(values) != 4 or not all(
                type(value) in (int, float) and 0 <= value <= 1 for value in values
            ):
                raise ValueError
            left, top, right, bottom = values
            if left >= right or top >= bottom:
                raise ValueError
            region = (left, top, right, bottom)
        except ValueError:
            raise HTTPException(422, "กรอบเลือกหัวเสียบไม่ถูกต้อง กรุณาเลือกใหม่") from None
    try:
        if model == mobileclip.MODEL_ID:
            prepared_image = prepare_image(image.file, region, rotation, size=mobileclip.IMAGE_SIZE, corner_padding=True)
        elif isinstance(model, OpenClipModel):
            size = CHECKPOINTS[model].size
            prepared_image = prepare_image(image.file, region, rotation, size=(size, size), corner_padding=True)
        else:
            prepared_image = prepare_image(image.file, region, rotation)
    except (Image.DecompressionBombError, OSError, ValueError):
        raise HTTPException(422, "ใช้ภาพนิ่ง JPG, PNG หรือ WebP ขนาดไม่เกิน 24 ล้านพิกเซล") from None

    if model == mobileclip.MODEL_ID:
        if not mobileclip.available():
            raise HTTPException(503, "ยังติดตั้ง MobileCLIP2-S0 ไม่ครบ กรุณาติดตั้งตาม README หรือเลือกโมเดลอื่น")
        try:
            return {"model_id": model, "attributes": [], **mobileclip.classify(prepared_image)}
        except Exception:
            logger.exception("Inference failed for %s", model)
            raise HTTPException(503, "MobileCLIP2-S0 ยังประมวลผลไม่ได้ กรุณาตรวจสอบไฟล์โมเดล") from None

    if isinstance(model, OpenClipModel):
        name = CHECKPOINTS[model].name
        if not openclip_models.available(model):
            raise HTTPException(503, f"ยังติดตั้ง {name} ไม่ครบ กรุณาติดตั้งตาม README หรือเลือกโมเดลอื่น")
        try:
            return {"model_id": model.value, "attributes": [], **openclip_models.classify(model, prepared_image)}
        except Exception:
            logger.exception("Inference failed for %s", model.value)
            raise HTTPException(503, f"{name} ยังประมวลผลไม่ได้ กรุณาตรวจสอบไฟล์โมเดล") from None

    if isinstance(model, SimilarityModel):
        try:
            return {"model_id": model.value, "attributes": [], **classify(model, prepared_image)}
        except Exception:
            logger.exception("Inference failed for %s", model.value)
            raise HTTPException(503, "โมเดลยังประมวลผลไม่ได้ กรุณาตรวจสอบน้ำหนัก ImageNet และชุดภาพอ้างอิง") from None

    path = model_path(model)
    if not path.is_file():
        raise HTTPException(503, f"{MODEL_NAMES[model]} ยังไม่มีไฟล์โมเดลที่เทรนแล้ว")
    try:
        scores = predict(path, prepared_image)
    except Exception:
        logger.exception("Inference failed for %s", model.value)
        raise HTTPException(503, "โมเดลยังประมวลผลไม่ได้ กรุณาตรวจสอบการตั้งค่าโมเดล") from None

    return {
        "model_id": model.value,
        "connector": summarize(scores),
        "attributes": [
            {
                "id": key,
                "label": label,
                "score": scores[key],
                "detected": scores[key] >= PRESENT_THRESHOLD,
            }
            for key, label in ATTRIBUTE_LABELS.items()
        ],
    }
