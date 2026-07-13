"""Pydantic models for API request/response schemas."""

from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    """Bounding box coordinates (normalized 0~1)."""

    x: float = Field(..., description="Center X coordinate")
    y: float = Field(..., description="Center Y coordinate")
    width: float = Field(..., description="Box width")
    height: float = Field(..., description="Box height")


class Detection(BaseModel):
    """Single object detection result."""

    class_id: int = Field(..., description="YOLO class index")
    class_name: str = Field(..., description="Original class name from model")
    category: str = Field(..., description="Mapped UI category (PET/CAN/PLASTIC/GENERAL)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score 0~1")
    bbox: BoundingBox = Field(..., description="Bounding box")


class GuideItem(BaseModel):
    """Guide information for a category."""

    category: str
    label: str
    guide: str


class DetectionResult(BaseModel):
    """Full detection result response."""

    detections: list[Detection]
    guides: list[GuideItem]
    has_detection: bool


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    model_loaded: bool
    version: str
