"""Guide Engine - Rule-based guide mapping module.

Loads mapping tables from JSON config files.
Does NOT generate sentences; only performs mapping.
"""

import json
import logging
from pathlib import Path

from backend.config.settings import CONFIG_DIR
from backend.models.schemas import Detection, GuideItem

logger = logging.getLogger(__name__)

_class_mapping: dict[str, str] = {}
_guide_data: dict[str, dict] = {}


def load_configs(
    class_mapping_path: Path = CONFIG_DIR / "class_mapping.json",
    guide_path: Path = CONFIG_DIR / "guide.json",
) -> None:
    """Load class_mapping.json and guide.json from config directory.

    Args:
        class_mapping_path: Path to class-to-category mapping JSON.
        guide_path: Path to category guide text JSON.
    """
    global _class_mapping, _guide_data

    with open(class_mapping_path, "r", encoding="utf-8") as f:
        _class_mapping = json.load(f)
    logger.info("Class mapping loaded: %d entries", len(_class_mapping))

    with open(guide_path, "r", encoding="utf-8") as f:
        _guide_data = json.load(f)
    logger.info("Guide data loaded: %d categories", len(_guide_data))


def map_class_to_category(class_name: str) -> str:
    """Map a YOLO class name to a UI category.

    Args:
        class_name: Original YOLO class name.

    Returns:
        Mapped category string (PET/CAN/PLASTIC/GENERAL).
    """
    return _class_mapping.get(class_name, "GENERAL")


def get_guides(detections: list[Detection]) -> list[GuideItem]:
    """Generate deduplicated guide items sorted by confidence.

    Multiple detections of the same category produce only one guide.
    Guides are ordered by highest confidence detection per category.

    Args:
        detections: List of Detection objects.

    Returns:
        List of GuideItem objects (deduplicated, sorted by confidence).
    """
    category_best: dict[str, float] = {}

    for det in detections:
        cat = det.category
        if cat not in category_best or det.confidence > category_best[cat]:
            category_best[cat] = det.confidence

    sorted_categories = sorted(
        category_best.keys(),
        key=lambda c: category_best[c],
        reverse=True,
    )

    guides: list[GuideItem] = []
    for cat in sorted_categories:
        info = _guide_data.get(cat, _guide_data.get("UNKNOWN"))
        if info:
            guides.append(
                GuideItem(category=cat, label=info["label"], guide=info["guide"])
            )

    return guides


def get_unknown_guide() -> GuideItem:
    """Return the default guide for unknown/unrecognized objects.

    Returns:
        GuideItem with UNKNOWN category data.
    """
    info = _guide_data.get("UNKNOWN", {})
    return GuideItem(
        category="UNKNOWN",
        label=info.get("label", "인식 불가"),
        guide=info.get("guide", "객체를 인식할 수 없습니다."),
    )
