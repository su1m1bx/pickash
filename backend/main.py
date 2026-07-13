"""PICKASH FastAPI Application.

AI-based smart waste separation helper.
"""

import base64
import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.config.settings import (
    API_DESCRIPTION,
    API_TITLE,
    API_VERSION,
    CATEGORY_COLORS,
    FALLBACK_MODEL_PATH,
    FRONTEND_DIR,
    MODEL_PATH,
    MOCK_MODE,
)
from backend.models.schemas import (
    BoundingBox,
    Detection,
    DetectionResult,
    HealthResponse,
)
from backend.services.guide_engine import (
    get_guides,
    get_unknown_guide,
    load_configs,
    map_class_to_category,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

if MOCK_MODE:
    from backend.services.mock_yolo import (
        is_model_loaded_mock as is_model_loaded,
        load_model_mock as load_model,
        predict_mock as predict,
    )
else:
    import cv2
    import numpy as np
    from backend.services.yolo_service import (
        is_model_loaded,
        load_model,
        predict,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load YOLO model and configs once at startup."""
    logger.info("Starting PICKASH server... (mock=%s)", MOCK_MODE)

    try:
        load_configs()
    except Exception as e:
        logger.error("Failed to load configs: %s", e)

    if not MOCK_MODE:
        try:
            load_model(MODEL_PATH)
        except FileNotFoundError:
            logger.warning(
                "Trained model not found at %s. Trying fallback: %s",
                MODEL_PATH,
                FALLBACK_MODEL_PATH,
            )
            try:
                load_model(FALLBACK_MODEL_PATH)
            except FileNotFoundError:
                logger.warning("No model found. Using mock mode.")
        except Exception as e:
            logger.error("Failed to load YOLO model: %s", e)

    logger.info("PICKASH server ready.")
    yield
    logger.info("Shutting down PICKASH server.")


app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/frontend", StaticFiles(directory=str(FRONTEND_DIR)), name="frontend")


@app.get("/", response_class=FileResponse)
async def root():
    """Serve the main HTML page."""
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint. Always returns 200."""
    return HealthResponse(
        status="ok",
        model_loaded=is_model_loaded(),
        version=API_VERSION,
    )


@app.post("/predict/frame")
async def predict_frame(frame_data: dict):
    """Receive base64-encoded frame and run detection.

    Request body:
        { "image": "<base64-encoded JPEG>" }
    """
    if not is_model_loaded():
        raise HTTPException(status_code=503, detail="YOLO model is not loaded")

    if not MOCK_MODE:
        try:
            img_bytes = base64.b64decode(frame_data["image"])
            np_arr = np.frombuffer(img_bytes, np.uint8)
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid image data: {e}")

        if frame is None:
            raise HTTPException(status_code=400, detail="Failed to decode image")
    else:
        frame = None

    start = time.perf_counter()

    raw_detections = predict(frame)
    inference_ms = round((time.perf_counter() - start) * 1000, 1)

    detections: list[Detection] = []
    for det in raw_detections:
        category = map_class_to_category(det["class_name"])
        detections.append(
            Detection(
                class_id=det["class_id"],
                class_name=det["class_name"],
                category=category,
                confidence=det["confidence"],
                bbox=BoundingBox(**det["bbox"]),
            )
        )

    detections.sort(key=lambda d: d.confidence, reverse=True)

    guides = get_guides(detections)
    has_detection = len(detections) > 0

    if not has_detection:
        guides = [get_unknown_guide()]

    result = DetectionResult(
        detections=detections,
        guides=guides,
        has_detection=has_detection,
    )

    logger.info(
        "Inference: %d detections, %d guides, %.1fms",
        len(detections),
        len(guides),
        inference_ms,
    )

    return result


@app.get("/categories")
async def get_categories():
    """Return category color mapping for frontend rendering."""
    return {"colors": CATEGORY_COLORS}
