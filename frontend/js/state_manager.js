/**
 * State Manager - Centralized application state.
 */

const state = {
    cameraActive: false,
    lastDetection: null,
    fps: { render: 0, api: 0 },
};

export function getState() {
    return state;
}

export function setCameraActive(active) {
    state.cameraActive = active;
}

export function setLastDetection(detection) {
    state.lastDetection = detection;
}

export function setFPS(type, value) {
    state.fps[type] = value;
}
