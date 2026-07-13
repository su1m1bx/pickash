/**
 * Renderer - Draws bounding boxes on the overlay canvas.
 *
 * Category colors:
 *   PET: Green, CAN: Blue, PLASTIC: Orange, GENERAL: Gray
 * Bounding box: 2px, corner radius 8px (drawn as rect for simplicity on canvas).
 */

const canvas = document.getElementById("overlay");
const ctx = canvas.getContext("2d");

export const COLORS = {
    PET: "#00c853",
    CAN: "#448aff",
    PLASTIC: "#ff9100",
    GENERAL: "#9e9e9e",
    UNKNOWN: "#ff5252",
};

let animFrameId = null;

function resizeCanvas() {
    const container = canvas.parentElement;
    canvas.width = container.clientWidth;
    canvas.height = container.clientHeight;
}

export function initRenderer() {
    resizeCanvas();
    window.addEventListener("resize", resizeCanvas);
}

export function startRenderLoop(videoEl, getDetections) {
    let frameCount = 0;
    let lastFpsTime = performance.now();

    function render() {
        const { width, height } = canvas;
        ctx.clearRect(0, 0, width, height);

        const detections = getDetections();

        if (detections && detections.detections) {
            for (const det of detections.detections) {
                drawBoundingBox(det, width, height);
            }
        }

        frameCount++;
        const now = performance.now();
        if (now - lastFpsTime >= 1000) {
            const renderFPS = frameCount;
            frameCount = 0;
            lastFpsTime = now;

            const fpsEl = document.getElementById("fps-display");
            if (fpsEl && detections) {
                const apiFPS = detections._apiFPS || 0;
                fpsEl.textContent = `렌더링: ${renderFPS}FPS | API: ${apiFPS}FPS`;
            }
        }

        animFrameId = requestAnimationFrame(render);
    }

    render();
}

export function stopRenderLoop() {
    if (animFrameId) {
        cancelAnimationFrame(animFrameId);
        animFrameId = null;
    }
    ctx.clearRect(0, 0, canvas.width, canvas.height);
}

function drawBoundingBox(det, canvasW, canvasH) {
    const { bbox, category, confidence } = det;
    const color = COLORS[category] || COLORS.GENERAL;

    const cx = bbox.x * canvasW;
    const cy = bbox.y * canvasH;
    const bw = bbox.width * canvasW;
    const bh = bbox.height * canvasH;

    const x = cx - bw / 2;
    const y = cy - bh / 2;

    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.beginPath();
    roundRect(ctx, x, y, bw, bh, 8);
    ctx.stroke();

    const label = `${category} ${Math.round(confidence * 100)}%`;
    ctx.font = "bold 13px -apple-system, sans-serif";
    const textW = ctx.measureText(label).width;

    ctx.fillStyle = color;
    roundRectFill(ctx, x, y - 22, textW + 12, 20, 6);

    ctx.fillStyle = "#fff";
    ctx.fillText(label, x + 6, y - 7);
}

function roundRect(ctx, x, y, w, h, r) {
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.arcTo(x + w, y, x + w, y + r, r);
    ctx.lineTo(x + w, y + h - r);
    ctx.arcTo(x + w, y + h, x + w - r, y + h, r);
    ctx.lineTo(x + r, y + h);
    ctx.arcTo(x, y + h, x, y + h - r, r);
    ctx.lineTo(x, y + r);
    ctx.arcTo(x, y, x + r, y, r);
}

function roundRectFill(ctx, x, y, w, h, r) {
    ctx.beginPath();
    roundRect(ctx, x, y, w, h, r);
    ctx.fill();
}
