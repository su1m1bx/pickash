"""YOLO inference service.

Model is loaded once at startup and reused for all predictions.
"""

import logging
from pathlib import Path

import numpy as np
from ultralytics import YOLO

from backend.config.settings import CONFIDENCE_THRESHOLD, IOU_THRESHOLD, MODEL_PATH

logger = logging.getLogger(__name__)

_model: YOLO | None = None


def load_model(model_path: Path = MODEL_PATH) -> None:
    """Load YOLO model once at application startup.

    Args:
        model_path: Path to the .pt weights file.

    Raises:
        FileNotFoundError: If model file does not exist.
    """
    global _model
    if not model_path.exists():
        logger.error("Model file not found: %s", model_path)
        raise FileNotFoundError(f"Model not found: {model_path}")

    _model = YOLO(str(model_path))
    logger.info("YOLO model loaded from %s", model_path)


def is_model_loaded() -> bool:
    """Check if model is currently loaded."""
    return _model is not None


def predict(
    frame: np.ndarray,
    confidence_threshold: float = CONFIDENCE_THRESHOLD,
    iou_threshold: float = IOU_THRESHOLD,
) -> list[dict]:
    """Run YOLO inference on a single frame.

    Args:
        frame: BGR image as numpy array.
        confidence_threshold: Minimum confidence to keep a detection.
        iou_threshold: NMS IoU threshold.

    Returns:
        List of detection dicts with keys:
            class_id, class_name, confidence, bbox (x, y, w, h).
    """
    if _model is None:
        logger.warning("Model not loaded, returning empty detections")
        return []

    results = _model.predict(
        source=frame,
        conf=confidence_threshold,
        iou=iou_threshold,
        verbose=False,
    )

    detections: list[dict] = []

    for result in results:
        if result.boxes is None:
            continue

        for box in result.boxes:
            cls_id = int(box.cls[0])
            cls_name = _model.names[cls_id]
            conf = float(box.conf[0])

            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            img_h, img_w = frame.shape[:2]

            cx = (x1 + x2) / 2 / img_w
            cy = (y1 + y2) / 2 / img_h
            bw = (x2 - x1) / img_w
            bh = (y2 - y1) / img_h

            detections.append(
                {
                    "class_id": cls_id,
                    "class_name": cls_name,
                    "confidence": round(conf, 4),
                    "bbox": {
                        "x": round(cx, 4),
                        "y": round(cy, 4),
                        "width": round(bw, 4),
                        "height": round(bh, 4),
                    },
                }
            )

    logger.debug("Detected %d objects", len(detections))
    return detections
