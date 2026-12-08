
import cv2
import mediapipe as mp
import numpy as np
import csv
import os
import time


# --------------------------------------------------
# 1. SETTINGS
# --------------------------------------------------

MODEL_PATH = "models/hand_landmarker.task"
DATASET_PATH = "data/gesture_dataset.csv"

SAMPLE_INTERVAL = 0.1

# Original five gestures + four application-control gestures
GESTURES = {
    "1": "MOVE",
    "2": "LEFT_CLICK",
    "3": "RIGHT_CLICK",
    "4": "SCROLL",
    "5": "PAUSE",
    "6": "OPEN_NOTEPAD",
    "7": "OPEN_CALCULATOR",
    "8": "OPEN_FILE_EXPLORER",
    "9": "CLOSE_APP"
}


# --------------------------------------------------
# 2. FEATURE EXTRACTION
# --------------------------------------------------

def extract_features(hand):

    landmarks = np.array([
        [point.x, point.y, point.z]
        for point in hand
    ], dtype=float)

    # Move wrist to origin
    landmarks = landmarks - landmarks[0]

    # Normalize hand size
    scale = np.max(np.linalg.norm(landmarks, axis=1))

    if scale == 0:
        return None

    landmarks = landmarks / scale

    # 21 landmarks x 3 coordinates = 63 features
    return landmarks.flatten()


# --------------------------------------------------
# 3. CSV SETUP
# --------------------------------------------------

feature_names = []

for i in range(21):
    feature_names.extend([
        f"x{i}",
        f"y{i}",
        f"z{i}"
    ])

header = feature_names + ["label"]

os.makedirs(os.path.dirname(DATASET_PATH), exist_ok=True)

file_exists = (
    os.path.exists(DATASET_PATH)
    and os.path.getsize(DATASET_PATH) > 0
)

if not file_exists:

    with open(DATASET_PATH, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)


# --------------------------------------------------
# 4. MEDIAPIPE SETUP
# --------------------------------------------------

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=MODEL_PATH
    ),
    running_mode=RunningMode.VIDEO,
    num_hands=1
)


# --------------------------------------------------
# 5. CAMERA AND COLLECTION VARIABLES
# --------------------------------------------------

camera = cv2.VideoCapture(0)

selected_gesture = None
recording = False

last_sample_time = 0

sample_counts = {
    gesture: 0
    for gesture in GESTURES.values()
}


# --------------------------------------------------
# 6. DATA COLLECTION
# --------------------------------------------------

try:

    if not camera.isOpened():
        raise RuntimeError("Could not access webcam.")

    with HandLandmarker.create_from_options(options) as landmarker:

        print("\n======================================")
        print("       GESTURE DATA COLLECTOR")
        print("======================================")

        print("\nORIGINAL GESTURES")
        print("1 - MOVE")
        print("2 - LEFT_CLICK")
        print("3 - RIGHT_CLICK")
        print("4 - SCROLL")
        print("5 - PAUSE")

        print("\nAPPLICATION CONTROL GESTURES")
        print("6 - OPEN_NOTEPAD (THUMBS UP)")
        print("7 - OPEN_CALCULATOR (THREE FINGERS)")
        print("8 - OPEN_FILE_EXPLORER (FOUR FINGERS)")
        print("9 - CLOSE_APP (THUMBS DOWN)")

        print("\nCONTROLS")
        print("SPACE - Start/stop recording")
        print("Q - Quit")
        print("======================================")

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

            hand_detected = False

            # --------------------------------------
            # HAND DETECTION
            # --------------------------------------

            if result.hand_landmarks:

                hand_detected = True

                hand = result.hand_landmarks[0]

                height, width, _ = frame.shape

                # Draw hand landmarks
                for point in hand:

                    px = int(point.x * width)
                    py = int(point.y * height)

                    cv2.circle(
                        frame,
                        (px, py),
                        5,
                        (0, 255, 0),
                        -1
                    )

                current_time = time.monotonic()

                # ----------------------------------
                # SAVE GESTURE SAMPLE
                # ----------------------------------

                if (
                    recording
                    and selected_gesture is not None
                    and current_time - last_sample_time >= SAMPLE_INTERVAL
                ):

                    features = extract_features(hand)

                    if features is not None:

                        with open(
                            DATASET_PATH,
                            "a",
                            newline=""
                        ) as file:

                            writer = csv.writer(file)

                            writer.writerow(
                                list(features) + [selected_gesture]
                            )

                        sample_counts[selected_gesture] += 1

                        last_sample_time = current_time

            # --------------------------------------
            # DISPLAY INFORMATION
            # --------------------------------------

            cv2.putText(
                frame,
                f"Gesture: {selected_gesture or 'NOT SELECTED'}",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            status = (
                "RECORDING" if recording
                else "NOT RECORDING"
            )

            cv2.putText(
                frame,
                status,
                (20, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255) if recording else (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Hand detected: {hand_detected}",
                (20, 105),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            # Display newly collected sample counts
            y_position = 145

            for gesture, count in sample_counts.items():

                cv2.putText(
                    frame,
                    f"{gesture}: {count}",
                    (20, y_position),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.48,
                    (255, 255, 255),
                    1
                )

                y_position += 27

            cv2.imshow(
                "Gesture Data Collector",
                frame
            )

            # --------------------------------------
            # KEYBOARD CONTROLS
            # --------------------------------------

            key = cv2.waitKey(1) & 0xFF

            # Select gesture using keys 1-9
            if key != 255 and chr(key) in GESTURES:

                selected_gesture = GESTURES[chr(key)]

                recording = False
                last_sample_time = 0

                print(
                    f"\nSelected gesture: {selected_gesture}"
                )

            # Start or stop recording
            elif key == 32:

                if selected_gesture is None:

                    print("Select a gesture first.")

                else:

                    recording = not recording
                    last_sample_time = 0

                    if recording:
                        print(
                            f"Recording {selected_gesture}..."
                        )
                    else:
                        print(
                            f"Stopped recording {selected_gesture}."
                        )

            # Quit
            elif key == ord("q"):

                break


except Exception as error:

    print("\nERROR:", error)


finally:

    camera.release()
    cv2.destroyAllWindows()

    print("\n======================================")
    print("       DATA COLLECTION FINISHED")
    print("======================================")

    for gesture, count in sample_counts.items():

        print(f"{gesture}: {count} new samples")

    print(f"\nDataset saved at: {DATASET_PATH}")
