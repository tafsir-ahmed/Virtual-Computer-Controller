
import cv2
import mediapipe as mp
import time

from src.gestures.scroll import ScrollDetector

MODEL_PATH = "models/hand_landmarker.task"

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=RunningMode.VIDEO,
    num_hands=1
)

scroll_detector = ScrollDetector()

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Could not access webcam.")

else:
    try:
        with HandLandmarker.create_from_options(options) as landmarker:

            print("Improved Two-Finger Detection Test Started!")
            print("Press Q to quit.")

            while True:

                success, frame = camera.read()

                if not success:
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

                message = "SHOW TWO FINGERS"
                color = (0, 0, 255)

                if result.hand_landmarks:

                    hand = result.hand_landmarks[0]

                    scroll_direction = scroll_detector.detect_scroll(hand)

                    if scroll_detector.two_fingers_active:

                        if scroll_direction == -1:
                            message = "SCROLL UP"
                            color = (0, 255, 0)

                        elif scroll_direction == 1:
                            message = "SCROLL DOWN"
                            color = (255, 0, 0)

                        else:
                            message = "TWO FINGERS - STABLE"
                            color = (0, 255, 255)

                    else:
                        message = "DETECTING TWO FINGERS..."
                        color = (0, 165, 255)

                    # Draw hand landmarks
                    for point in hand:

                        x = int(point.x * frame.shape[1])
                        y = int(point.y * frame.shape[0])

                        cv2.circle(
                            frame,
                            (x, y),
                            5,
                            (0, 255, 0),
                            -1
                        )

                else:

                    scroll_detector.reset()

                cv2.putText(
                    frame,
                    message,
                    (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    f"Activation: {scroll_detector.activation_count}/5",
                    (20, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                cv2.imshow(
                    "Improved Two-Finger Detection",
                    frame
                )

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

    finally:
        camera.release()
        cv2.destroyAllWindows()

        print("Scroll test stopped.")
