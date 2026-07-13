/**
 * API Client - Handles all HTTP communication with throttling.
 *
 * - POST /predict/frame with base64 JPEG
 * - GET /health
 * - Throttling: max 2-3 API calls per second (~300-500ms interval)
 * - In-flight request guard: won't send if previous request is pending
 */

const API_BASE = "";

const THROTTLE_INTERVAL_MS = 400;

let lastCallTime = 0;
let inflight = false;

export async function checkHealth() {
    try {
        const res = await fetch(`${API_BASE}/health`);
        return await res.json();
    } catch {
        return { status: "error", model_loaded: false };
    }
}

export async function predict(base64JPEG) {
    const now = Date.now();
    const elapsed = now - lastCallTime;

    if (inflight) {
        return null;
    }

    if (elapsed < THROTTLE_INTERVAL_MS) {
        return null;
    }

    inflight = true;
    lastCallTime = Date.now();

    try {
        const res = await fetch(`${API_BASE}/predict/frame`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ image: base64JPEG }),
            signal: AbortSignal.timeout(3000),
        });

        if (!res.ok) {
            console.warn("Predict API error:", res.status);
            return null;
        }

        return await res.json();
    } catch (err) {
        console.warn("Predict request failed:", err.message);
        return null;
    } finally {
        inflight = false;
    }
}
