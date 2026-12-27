// Finds face landmarks with MediaPipe (runs inside the browser).
import { FaceLandmarker, FilesetResolver }
  from "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@1.5.0/vision_bundle.mjs";

const WASM_URL = "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@1.5.0/wasm";
const MODEL_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task";

// detection is the expensive part, so run it at most 20 times per second
const MIN_INTERVAL = 50; // milliseconds

export async function createFaceTracker() {
  const files = await FilesetResolver.forVisionTasks(WASM_URL);
  const create = (delegate) => FaceLandmarker.createFromOptions(files, {
    baseOptions: { modelAssetPath: MODEL_URL, delegate },
    runningMode: "VIDEO",
    numFaces: 1,
  });

  let landmarker;
  try {
    landmarker = await create("GPU");
  } catch (error) {
    console.warn("GPU not available, using CPU:", error);
    landmarker = await create("CPU");
  }

  let landmarks = null;
  let lastRun = 0;
  let lastFrame = -1;

  // returns the latest landmark list, or null if there is no face
  return (video) => {
    const now = performance.now();
    // skip if it is too soon or the camera has no new frame yet
    if (now - lastRun >= MIN_INTERVAL && video.currentTime !== lastFrame) {
      lastRun = now;
      lastFrame = video.currentTime;
      landmarks = landmarker.detectForVideo(video, now).faceLandmarks[0] ?? null;
    }
    return landmarks;
  };
}
