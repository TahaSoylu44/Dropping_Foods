from pathlib import Path
import time

import cv2
import mediapipe as mp

MODEL_PATH = Path(__file__).parents[1] / "models" / "face_landmarker.task"


class FaceTracker:
    def __init__(self):
        options = mp.tasks.vision.FaceLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL_PATH)),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_faces=1,
        )
        self.landmarker = mp.tasks.vision.FaceLandmarker.create_from_options(options)

    def detect(self, frame_bgr):
        """Return the list of face landmarks, or None if there is no face."""
        # OpenCV gives BGR, MediaPipe expects RGB
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        timestamp_ms = int(time.monotonic() * 1000)
        result = self.landmarker.detect_for_video(image, timestamp_ms)
        return result.face_landmarks[0] if result.face_landmarks else None

    def close(self):
        self.landmarker.close()
