# PICKASH

AI 기반 스마트 분리배출 도우미 — 카메라로 사물을 비추면 YOLO 객체 탐지로 종류를 인식하고, 올바른 분리배출 방법을 즉시 안내합니다.

## 개요

기존 분리배출 안내 서비스는 대부분 "이게 뭔지 검색"해야 하는 방식입니다. PICKASH는 검색 대신 **객체 탐지(Object Detection)** 를 사용해, 사용자가 쓰레기의 이름을 몰라도 카메라만 비추면 바로 안내를 받을 수 있게 합니다.

- 프론트엔드: 브라우저 카메라(`getUserMedia`)로 프레임을 캡처해 서버에 전송
- 백엔드: FastAPI + YOLOv8(`ultralytics`)로 실시간 추론
- 인식된 사물은 4가지 배출 카테고리(`PET` / `CAN` / `PLASTIC` / `GENERAL`)로 매핑되어 안내 문구와 함께 화면에 표시됩니다.

## 폴더 구조

```
pickash/
├── backend/
│   ├── main.py                    # FastAPI 앱, 엔드포인트, 서버 생명주기(lifespan)
│   ├── config/
│   │   ├── settings.py            # 모델 경로, 임계값, 카테고리 색상 등 설정
│   │   ├── class_mapping.json     # 15개 인식 클래스 → 4개 배출 카테고리 매핑
│   │   └── guide.json             # 카테고리별 분리배출 안내 문구
│   ├── models/
│   │   └── schemas.py             # Pydantic 요청/응답 모델
│   └── services/
│       ├── yolo_service.py        # YOLO 모델 로드 및 추론
│       └── guide_engine.py        # 탐지 결과 → 안내 문구 변환 로직
│
├── frontend/
│   ├── index.html                 # 메인 페이지
│   ├── css/style.css              # 스타일시트
│   └── js/
│       ├── app.js                 # 엔트리 포인트, 오케스트레이션
│       ├── camera_manager.js      # 카메라 접근 및 프레임 캡처
│       ├── api_client.js          # 서버 통신 (throttling 포함)
│       ├── renderer.js            # 탐지 결과 바운딩 박스 렌더링
│       └── state_manager.js       # 프론트엔드 상태 관리
│
├── models/pickash/                # 학습 산출물 (args.yaml, 학습 샘플 이미지 등)
│                                   # ⚠ weights/best.pt는 학습 후에만 생성됨 (기본 저장소엔 없음)
├── yolov8n.pt                     # 커스텀 모델이 없을 때 쓰는 fallback 사전학습 가중치
├── train.py                       # YOLO 학습 스크립트
├── main.py                        # (임시) 루트 진입점, 서비스 실행에는 사용되지 않음
└── pyproject.toml / uv.lock       # 의존성 정의 (uv 기반)
```

## 요구 사항

- Python >= 3.11
- [uv](https://docs.astral.sh/uv/) (의존성 관리 및 실행)

주요 의존성 (`pyproject.toml`): `fastapi`, `uvicorn[standard]`, `ultralytics`, `opencv-python-headless`, `numpy`, `pydantic`

## 실행 방법

```bash
uv sync
uv run uvicorn backend.main:app --reload
```

서버가 뜨면 브라우저에서 `http://localhost:8000` 접속 (FastAPI가 `frontend/`를 정적 파일로 서빙).

### 모델 로드 우선순위

1. `models/pickash/weights/best.pt` (커스텀 학습 모델)
2. 위 파일이 없으면 `yolov8n.pt` (fallback)
3. 둘 다 없으면 탐지 기능 없이 서버만 구동

## 알려진 이슈

- **`weights/best.pt`가 저장소에 포함되어 있지 않음.** 학습을 직접 돌려서 생성하거나, 별도로 파일을 받아 `models/pickash/weights/best.pt` 경로에 넣어야 합니다.
- fallback 모델(`yolov8n.pt`)로 로드될 경우, `ultralytics` 라이브러리가 시작 시 내부적으로 네트워크 체크를 시도합니다. 인터넷 연결이 없거나 막혀 있는 환경에서는 이 부분에서 **에러 없이 무한 대기**할 수 있습니다. 이 경우 서버가 시작을 못 마치므로 브라우저에서 계속 로딩 상태로 보입니다.

## API 엔드포인트

| Method | Path | 설명 |
|---|---|---|
| GET | `/` | 프론트엔드 메인 페이지 반환 |
| GET | `/health` | 서버/모델 로드 상태 확인 |
| POST | `/predict/frame` | base64 JPEG 프레임을 받아 탐지 결과(`detections`, `guides`) 반환 |
| GET | `/categories` | 카테고리별 색상 정보 반환 (프론트 렌더링용) |

## 인식 클래스 → 배출 카테고리

`backend/config/class_mapping.json` 기준, 15개 인식 클래스가 4개 배출 카테고리로 매핑됩니다.

| 카테고리 | 대상 클래스 |
|---|---|
| PET | bottle, plastic bottle, plastic bottle cap |
| CAN | can, pop tab |
| PLASTIC | cup, handbag, plastic bag |
| GENERAL | wine glass, bowl, backpack, suitcase, cardboard, drink carton, glass bottle, paper |

카테고리별 안내 문구는 `backend/config/guide.json`에서 관리됩니다.