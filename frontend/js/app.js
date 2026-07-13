/**
 * PICKASH Application Entry Point.
 *
 * Orchestrates camera, renderer, API client, and state.
 */

import { startCamera, stopCamera, captureFrame, getVideoElement } from "./camera_manager.js";
import { predict, checkHealth } from "./api_client.js";
import { COLORS, initRenderer, startRenderLoop, stopRenderLoop } from "./renderer.js";
import {
    getState,
    setCameraActive,
    setLastDetection,
    setFPS,
} from "./state_manager.js";

const btnStart = document.getElementById("btn-start");
const btnStop = document.getElementById("btn-stop");
const statusText = document.getElementById("status-text");
const guideContent = document.getElementById("guide-content");
const detectionList = document.getElementById("detection-list");

let apiFrameCount = 0;
let apiLastFpsTime = performance.now();

function updateStatus(text) {
    statusText.textContent = text;
}

function updateGuidePanel(result) {
    if (!result || !result.guides || result.guides.length === 0) {
        guideContent.innerHTML =
            '<p class="guide-panel__empty">객체를 카메라에 비추면 가이드가 표시됩니다.</p>';
        detectionList.innerHTML = "";
        return;
    }

    let html = "";
    for (const g of result.guides) {
        html += `
            <div class="guide-item guide-item--${g.category}">
                <div class="guide-item__label">${g.label}</div>
                <div class="guide-item__text">${g.guide}</div>
            </div>
        `;
    }
    guideContent.innerHTML = html;

    let detHtml = "";
    for (const d of result.detections) {
        const dotColor = COLORS[d.category] || COLORS.GENERAL;
        detHtml += `
            <li class="detection-info__item">
                <span class="detection-info__name">
                    <span class="detection-info__dot" style="background:${dotColor}"></span>
                    ${d.class_name} (${d.category})
                </span>
                <span class="detection-info__conf">${Math.round(d.confidence * 100)}%</span>
            </li>
        `;
    }
    detectionList.innerHTML = detHtml;
}

async function apiLoop() {
    const state = getState();
    if (!state.cameraActive) return;

    const frame = captureFrame();
    if (frame) {
        const result = await predict(frame);

        if (result) {
            setLastDetection(result);

            apiFrameCount++;
            const now = performance.now();
            if (now - apiLastFpsTime >= 1000) {
                setFPS("api", apiFrameCount);
                apiFrameCount = 0;
                apiLastFpsTime = now;
            }

            result._apiFPS = state.fps.api;
            updateGuidePanel(result);
        }
    }

    setTimeout(apiLoop, 333);
}

btnStart.addEventListener("click", async () => {
    updateStatus("카메라 시작 중...");

    const ok = await startCamera();
    if (!ok) {
        updateStatus("카메라 접근 실패");
        return;
    }

    setCameraActive(true);
    btnStart.disabled = true;
    btnStop.disabled = false;
    updateStatus("감지 중...");

    initRenderer();

    const videoEl = getVideoElement();
    startRenderLoop(videoEl, () => getState().lastDetection);

    apiLoop();
});

btnStop.addEventListener("click", () => {
    setCameraActive(false);
    setLastDetection(null);
    stopCamera();
    stopRenderLoop();
    btnStart.disabled = false;
    btnStop.disabled = true;
    updateStatus("대기 중");
    updateGuidePanel(null);
});

checkHealth().then((h) => {
    if (!h.model_loaded) {
        updateStatus("모델이 로드되지 않았습니다. 모델 파일을 확인하세요.");
    }
});
