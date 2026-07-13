"""Train YOLOv8n on the trash detection dataset.

Usage:
    python train.py fast    # 10분 이내 (데이터 10%, 10 epoch)
    python train.py full    # 수시간 (전체 데이터, 50 epoch)
"""

import sys

from ultralytics import YOLO

DATA_YAML = "/Users/3x1n/Downloads/yolov8-trash-detections.v6i.yolov8/data.yaml"
OUTPUT_DIR = "/Users/3x1n/Documents/Esop/AI/pickash/models"

PRESETS = {
    "fast": {"epochs": 10, "imgsz": 640, "batch": 8, "fraction": 0.1, "patience": 3},
    "full": {"epochs": 50, "imgsz": 640, "batch": 16, "fraction": 1.0, "patience": 10},
}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "fast"
    cfg = PRESETS.get(mode)
    if not cfg:
        print(f"Unknown mode: {mode}. Use 'fast' or 'full'.")
        sys.exit(1)

    print(f"Training mode: {mode} | {cfg}")
    model = YOLO("yolov8n.pt")
    model.train(
        data=DATA_YAML,
        project=OUTPUT_DIR,
        name="pickash",
        exist_ok=True,
        verbose=True,
        device="mps",
        **cfg,
    )
    print("Training complete.")
