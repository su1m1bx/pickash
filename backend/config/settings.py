"""Application configuration settings.

All configuration values are centralized here.
No hardcoded values in business logic.
"""

import os
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent.parent
MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "pickash" / "weights" / "best.pt"
FALLBACK_MODEL_PATH = BASE_DIR / "yolov8n.pt"
CONFIG_DIR = BASE_DIR / "backend" / "config"
FRONTEND_DIR = BASE_DIR / "frontend"

# ── Mode ───────────────────────────────────────────────────────────────
MOCK_MODE: bool = os.getenv("PICKASH_MOCK", "0") == "1"

# ── YOLO ───────────────────────────────────────────────────────────────
CONFIDENCE_THRESHOLD: float = 0.50
IOU_THRESHOLD: float = 0.45

# ── FastAPI ────────────────────────────────────────────────────────────
API_TITLE: str = "PICKASH API"
API_DESCRIPTION: str = "AI 기반 스마트 분리배출 도우미"
API_VERSION: str = "1.1.0"

# ── Detection Category Colors (BGR for OpenCV) ─────────────────────────
CATEGORY_COLORS: dict[str, tuple[int, int, int]] = {
    "PET": (0, 200, 0),
    "CAN": (200, 100, 0),
    "PLASTIC": (0, 140, 255),
    "GENERAL": (128, 128, 128),
}
