
import cv2
import mediapipe as mp
import time

from src.ml.feature_extractor import extract_features
from src.ml.predict_gesture import predict_gesture
from src.ml.prediction_smoother import PredictionSmoother


MODEL_PATH = "models/hand_landmarker.task"

# Create prediction smoother.
smoother = PredictionSmoother(window_size=5)

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=RunningMode.VIDEO,
    num_hands=1
)

camera = cv2.VideoCapture(0)

try:
    if not camera.isOpened():
        raise RuntimeError("Could not access webcam.")

    with HandLandmarker.create_from_options(options) as landmarker:

        print("Live ML gesture test started.")
        print("Press Q to quit.")

        while True:
            success, frame = camera.read()

            if not success:
                print("Could not read camera frame.")
                break

            frame = cv2.flip(frame, 1)

            rgb_frame = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            timestamp_ms = time.monotonic_ns() // 1_000_000

            result = landmarker.detect_for_video(
                mp_image,
                timestamp_ms
            )

            raw_gesture = "NO HAND"
            smoothed_gesture = "NO HAND"
            confidence = 0.0

            if result.hand_landmarks:
                hand = result.hand_landmarks[0]

                features = extract_features(hand)

                if features is not None:

                    raw_gesture, confidence = predict_gesture(features)

                    smoothed_gesture = smoother.update(raw_gesture)

                height, width, _ = frame.shape

                for point in hand:
                    px = int(point.x * width)
                    py = int(point.y * height)

                    cv2.circle(
                        frame,
                        (px, py),
                        4,
                        (0, 255, 0),
                        -1
                    )

            else:
                smoother.reset()

            cv2.putText(
                frame,
                f"Raw: {raw_gesture}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 165, 255),
                2
            )

            cv2.putText(
                frame,
                f"Smoothed: {smoothed_gesture}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Confidence: {confidence:.2f}",
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            cv2.imshow(
                "Live ML Gesture Recognition",
                frame
            )

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

except Exception as error:
    print("Error:", error)

finally:
    camera.release()
    cv2.destroyAllWindows()
    print("Live ML test finished.")
