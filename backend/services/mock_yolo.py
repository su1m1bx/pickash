"""Mock YOLO service for UI testing without model."""

import random

MOCK_CLASSES = [
    {"class_id": 39, "class_name": "bottle", "confidence": 0.87},
    {"class_id": 41, "class_name": "cup", "confidence": 0.72},
    {"class_id": 40, "class_name": "wine glass", "confidence": 0.65},
    {"class_id": 45, "class_name": "bowl", "confidence": 0.58},
]


def load_model_mock() -> None:
    """No-op for mock mode."""
    pass


def is_model_loaded_mock() -> bool:
    """Always returns True in mock mode."""
    return True


def predict_mock(frame=None) -> list[dict]:
    """Return 1~2 random mock detections."""
    n = random.randint(1, 2)
    picks = random.sample(MOCK_CLASSES, min(n, len(MOCK_CLASSES)))
    detections = []
    for p in picks:
        detections.append({
            "class_id": p["class_id"],
            "class_name": p["class_name"],
            "confidence": round(p["confidence"] + random.uniform(-0.1, 0.1), 4),
            "bbox": {
                "x": round(random.uniform(0.3, 0.7), 4),
                "y": round(random.uniform(0.3, 0.7), 4),
                "width": round(random.uniform(0.1, 0.25), 4),
                "height": round(random.uniform(0.15, 0.35), 4),
            },
        })
    return detections
