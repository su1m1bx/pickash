"""PICKASH - Zero-dependency dev server.

No pip install needed. Uses only Python stdlib.

    python run.py
"""

import json
import random
import sys
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

PORT = 8000
BASE = Path(__file__).resolve().parent
FRONTEND = BASE / "frontend"

MOCK_DETECTIONS = [
    {"class_id": 39, "class_name": "bottle"},
    {"class_id": 41, "class_name": "cup"},
    {"class_id": 40, "class_name": "wine glass"},
    {"class_id": 45, "class_name": "bowl"},
]


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self._json_response(200, {
                "status": "ok",
                "model_loaded": True,
                "version": "1.1.0-mock",
            })
        elif self.path == "/" or self.path == "/index.html":
            self._serve_file(FRONTEND / "index.html", "text/html")
        elif self.path.startswith("/frontend/"):
            rel = self.path[len("/frontend/"):]
            file = FRONTEND / rel
            if file.exists():
                ct = self._content_type(rel)
                self._serve_file(file, ct)
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/predict/frame":
            n = random.randint(1, 2)
            picks = random.sample(MOCK_DETECTIONS, n)
            detections = []
            for p in picks:
                detections.append({
                    "class_id": p["class_id"],
                    "class_name": p["class_name"],
                    "category": self._map(p["class_name"]),
                    "confidence": round(random.uniform(0.55, 0.95), 4),
                    "bbox": {
                        "x": round(random.uniform(0.3, 0.7), 4),
                        "y": round(random.uniform(0.3, 0.7), 4),
                        "width": round(random.uniform(0.1, 0.25), 4),
                        "height": round(random.uniform(0.15, 0.35), 4),
                    },
                })
            guides = []
            seen = set()
            for d in sorted(detections, key=lambda x: x["confidence"], reverse=True):
                cat = d["category"]
                if cat not in seen:
                    seen.add(cat)
                    guides.append({
                        "category": cat,
                        "label": self._label(cat),
                        "guide": self._guide_text(cat),
                    })

            self._json_response(200, {
                "detections": detections,
                "guides": guides,
                "has_detection": True,
            })
        else:
            self.send_error(404)

    def _json_response(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def _serve_file(self, path, content_type):
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def _content_type(self, name):
        ext = Path(name).suffix
        return {
            ".html": "text/html",
            ".css": "text/css",
            ".js": "application/javascript",
            ".json": "application/json",
            ".png": "image/png",
            ".jpg": "image/jpeg",
        }.get(ext, "application/octet-stream")

    @staticmethod
    def _map(cls):
        return {
            "bottle": "PET",
            "cup": "PLASTIC",
            "wine glass": "GENERAL",
            "bowl": "GENERAL",
        }.get(cls, "GENERAL")

    @staticmethod
    def _label(cat):
        return {
            "PET": "PET (페트병)",
            "CAN": "CAN (캔/금속)",
            "PLASTIC": "PLASTIC (플라스틱)",
            "GENERAL": "GENERAL (일반쓰레기)",
        }.get(cat, cat)

    @staticmethod
    def _guide_text(cat):
        return {
            "PET": "라벨을 제거하고 뚜껑을 분리한 후 찌그러뜨려 분리배출하세요.",
            "CAN": "이물질을 제거하고 찌그러뜨려 분리배출하세요.",
            "PLASTIC": "내용물을 비우고 일반플라스틱으로 분리배출하세요.",
            "GENERAL": "해당 품목은 일반쓰레기로 배출하세요.",
        }.get(cat, "객체를 인식할 수 없습니다.")

    def log_message(self, fmt, *args):
        print(f"  {args[0]}")


if __name__ == "__main__":
    print(f"PICKASH running at http://localhost:{PORT}")
    print("Press Ctrl+C to stop\n")
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        server.server_close()
