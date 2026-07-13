/**
 * Camera Manager - Handles camera access and frame capture.
 *
 * Uses getUserMedia with rear camera preference.
 * Provides canvas-based frame capture as base64 JPEG.
 */

const videoEl = document.getElementById("camera");
const placeholderEl = document.getElementById("camera-placeholder");

let stream = null;

export async function startCamera() {
    const constraints = {
        video: {
            facingMode: { ideal: "environment" },
            width: { ideal: 640 },
            height: { ideal: 480 },
        },
        audio: false,
    };

    try {
        stream = await navigator.mediaDevices.getUserMedia(constraints);
        videoEl.srcObject = stream;
        await videoEl.play();
        placeholderEl.classList.add("hidden");
        return true;
    } catch (err) {
        console.error("Camera access failed:", err);
        return false;
    }
}

export function stopCamera() {
    if (stream) {
        stream.getTracks().forEach((t) => t.stop());
        stream = null;
    }
    videoEl.srcObject = null;
    placeholderEl.classList.remove("hidden");
}

export function captureFrame() {
    if (!videoEl.srcObject || videoEl.readyState < 2) {
        return null;
    }

    const canvas = document.createElement("canvas");
    canvas.width = videoEl.videoWidth;
    canvas.height = videoEl.videoHeight;

    const ctx = canvas.getContext("2d");
    ctx.drawImage(videoEl, 0, 0);

    return canvas.toDataURL("image/jpeg", 0.8).split(",")[1];
}

export function getVideoElement() {
    return videoEl;
}
