
import cv2
import mediapipe as mp
import pyautogui
import time

from src.ml.feature_extractor import extract_features
from src.ml.predict_gesture import predict_gesture
from src.ml.prediction_smoother import PredictionSmoother

from src.gestures.scroll import ScrollDetector

from src.controller.state_machine import (
    StateMachine,
    AgentState
)

from src.agent.task_executor import TaskExecutor


# --------------------------------------------------
# 1. SETTINGS
# --------------------------------------------------

pyautogui.PAUSE = 0

MODEL_PATH = "models/hand_landmarker.task"

SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()

SMOOTHING = 0.20
MOVEMENT_GAIN = 0.75
CLICK_DELAY = 0.08

SCROLL_AMOUNT = 3

WINDOW_NAME = "ML Hand Gesture Controller"

APPLICATION_ACTION_COOLDOWN = 2.0


# --------------------------------------------------
# 2. MEDIAPIPE SETUP
# --------------------------------------------------

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.4
)


# --------------------------------------------------
# 3. CONTROLLER VARIABLES
# --------------------------------------------------

camera = cv2.VideoCapture(0)

agent = StateMachine()

task_executor = TaskExecutor()

scroll_detector = ScrollDetector()

prediction_smoother = PredictionSmoother(
    window_size=5,
    required_votes=4
)

mouse_button_down = False

pinch_start_time = None

smooth_x = None
smooth_y = None

last_mouse_x = None
last_mouse_y = None

previous_gesture = None

# Allows the first application gesture immediately.
last_application_action_time = float("-inf")


# FPS measurement variables
fps_start_time = time.perf_counter()
controller_start_time = time.perf_counter()

fps_frame_count = 0
total_frames = 0
current_fps = 0.0


# Detailed performance profiling
profile = {
    "camera": [],
    "mediapipe": [],
    "feature_extraction": [],
    "knn_prediction": [],
    "controller_actions": [],
    "display": []
}


# --------------------------------------------------
# 4. CURSOR MOVEMENT FUNCTION
# --------------------------------------------------

def move_cursor(hand):

    global smooth_x, smooth_y
    global last_mouse_x, last_mouse_y

    index_tip = hand[8]

    raw_x = int(index_tip.x * (SCREEN_WIDTH - 1))
    raw_y = int(index_tip.y * (SCREEN_HEIGHT - 1))

    target_x = int(
        SCREEN_WIDTH / 2
        + (raw_x - SCREEN_WIDTH / 2) * MOVEMENT_GAIN
    )

    target_y = int(
        SCREEN_HEIGHT / 2
        + (raw_y - SCREEN_HEIGHT / 2) * MOVEMENT_GAIN
    )

    if smooth_x is None:

        smooth_x = target_x
        smooth_y = target_y

    else:

        smooth_x = (
            SMOOTHING * target_x
            + (1 - SMOOTHING) * smooth_x
        )

        smooth_y = (
            SMOOTHING * target_y
            + (1 - SMOOTHING) * smooth_y
        )

    screen_x = max(
        0,
        min(SCREEN_WIDTH - 1, int(smooth_x))
    )

    screen_y = max(
        0,
        min(SCREEN_HEIGHT - 1, int(smooth_y))
    )

    if (
        last_mouse_x is None
        or abs(screen_x - last_mouse_x) >= 3
        or abs(screen_y - last_mouse_y) >= 3
    ):

        pyautogui.moveTo(screen_x, screen_y)

        last_mouse_x = screen_x
        last_mouse_y = screen_y

    return screen_x, screen_y


# --------------------------------------------------
# 5. APPLICATION GESTURE EXECUTION
# --------------------------------------------------

def execute_application_gesture(
    current_state,
    current_time
):

    global last_application_action_time

    # Check cooldown
    if (
        current_time - last_application_action_time
        < APPLICATION_ACTION_COOLDOWN
    ):

        return "APPLICATION ACTION - WAIT", (0, 255, 255)

    # Release any held mouse button
    global mouse_button_down
    global pinch_start_time

    if mouse_button_down:

        pyautogui.mouseUp(button="left")
        mouse_button_down = False

    pinch_start_time = None

    scroll_detector.reset()

    success = False

    # Open Notepad
    if current_state == AgentState.OPEN_NOTEPAD:

        action = {
            "action": "launch_application",
            "application": "notepad"
        }

        success = task_executor.execute_action(action)

        message = (
            "NOTEPAD OPEN REQUEST SENT"
            if success else "NOTEPAD LAUNCH FAILED"
        )

    # Open Calculator
    elif current_state == AgentState.OPEN_CALCULATOR:

        action = {
            "action": "launch_application",
            "application": "calculator"
        }

        success = task_executor.execute_action(action)

        message = (
            "CALCULATOR OPEN REQUEST SENT"
            if success else "CALCULATOR LAUNCH FAILED"
        )

    # Open File Explorer
    elif current_state == AgentState.OPEN_FILE_EXPLORER:

        action = {
            "action": "launch_application",
            "application": "file_explorer"
        }

        success = task_executor.execute_action(action)

        message = (
            "FILE EXPLORER OPEN REQUEST SENT"
            if success else "FILE EXPLORER LAUNCH FAILED"
        )

    # Close supported active application
    elif current_state == AgentState.CLOSE_APP:

        success = task_executor.close_active_application()

        message = (
            "CLOSE REQUEST SENT"
            if success else "CLOSE REQUEST FAILED"
        )

    else:

        message = "UNKNOWN APPLICATION ACTION"

    last_application_action_time = current_time

    color = (0, 255, 0) if success else (0, 0, 255)

    return message, color


# --------------------------------------------------
# 6. START CAMERA
# --------------------------------------------------

if not camera.isOpened():

    print("Could not access webcam.")

else:

    try:

        cv2.namedWindow(
            WINDOW_NAME,
            cv2.WINDOW_NORMAL
        )

        cv2.resizeWindow(
            WINDOW_NAME,
            1200,
            700
        )

        cv2.moveWindow(
            WINDOW_NAME,
            100,
            50
        )

        with HandLandmarker.create_from_options(options) as landmarker:

            print("\nML Hand Gesture Controller Started!")
            print("---------------------------------------")
            print("KNN: Gesture recognition")
            print("Index finger: Move cursor")
            print("Thumb + Index: Left click / Drag")
            print("Thumb + Middle: Right click")
            print("Two fingers: Scroll")
            print("Open palm: Pause")
            print("---------------------------------------")
            print("APPLICATION GESTURES")
            print("Thumbs up: Open Notepad")
            print("Three fingers: Open Calculator")
            print("Four fingers: Open File Explorer")
            print("Thumbs down: Close supported active application")
            print("---------------------------------------")
            print("ESC: Emergency stop")
            print("Q: Normal exit")
            print("---------------------------------------")

            # ------------------------------------------
            # 7. MAIN LOOP
            # ------------------------------------------

            while True:

                # --------------------------------------
                # 7A. CAMERA TIMING
                # --------------------------------------

                stage_start = time.perf_counter()

                success, frame = camera.read()

                profile["camera"].append(
                    (time.perf_counter() - stage_start) * 1000
                )

                if not success:
                    break

                total_frames += 1
                fps_frame_count += 1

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

                # --------------------------------------
                # 7B. MEDIAPIPE TIMING
                # --------------------------------------

                stage_start = time.perf_counter()

                result = landmarker.detect_for_video(
                    mp_image,
                    timestamp_ms
                )

                profile["mediapipe"].append(
                    (time.perf_counter() - stage_start) * 1000
                )

                screen_x = None
                screen_y = None

                raw_gesture = "NONE"
                smoothed_gesture = "NONE"
                confidence = 0.0

                scroll_direction = 0

                message = "NO HAND DETECTED"
                color = (255, 0, 0)

                # --------------------------------------
                # 8. HAND DETECTION
                # --------------------------------------

                if result.hand_landmarks:

                    hand = result.hand_landmarks[0]

                    # ----------------------------------
                    # 8A. FEATURE EXTRACTION
                    # ----------------------------------

                    stage_start = time.perf_counter()

                    features = extract_features(hand)

                    profile["feature_extraction"].append(
                        (time.perf_counter() - stage_start) * 1000
                    )

                    if features is not None:

                        # ----------------------------------
                        # 8B. KNN PREDICTION
                        # ----------------------------------

                        stage_start = time.perf_counter()

                        raw_gesture, confidence = predict_gesture(
                            features
                        )

                        profile["knn_prediction"].append(
                            (time.perf_counter() - stage_start) * 1000
                        )

                        smoothed_gesture = prediction_smoother.update(
                            raw_gesture
                        )

                        # ----------------------------------
                        # 8C. SCROLL DETECTION
                        # ----------------------------------

                        if smoothed_gesture == "PAUSE":

                            scroll_detector.reset()

                        else:

                            scroll_direction = scroll_detector.detect_scroll(
                                hand
                            )

                        effective_gesture = smoothed_gesture

                        if (
                            smoothed_gesture == "SCROLL"
                            and not scroll_detector.two_fingers_active
                        ):

                            effective_gesture = "MOVE"

                        # ----------------------------------
                        # 8D. STATE MACHINE
                        # ----------------------------------

                        action_start = time.perf_counter()

                        current_state = agent.update(
                            hand_detected=True,
                            predicted_gesture=effective_gesture,
                            mouse_button_down=mouse_button_down
                        )

                        right_click_event = (
                            smoothed_gesture == "RIGHT_CLICK"
                            and previous_gesture != "RIGHT_CLICK"
                        )

                        # ----------------------------------
                        # 9. APPLICATION ACTIONS
                        # ----------------------------------

                        application_states = (
                            AgentState.OPEN_NOTEPAD,
                            AgentState.OPEN_CALCULATOR,
                            AgentState.OPEN_FILE_EXPLORER,
                            AgentState.CLOSE_APP
                        )

                        if current_state in application_states:

                            # Trigger only once when entering
                            # a new application gesture.
                            if smoothed_gesture != previous_gesture:

                                message, color = execute_application_gesture(
                                    current_state,
                                    time.monotonic()
                                )

                            else:

                                message = current_state.value + " - HOLD"
                                color = (255, 255, 0)

                        # ----------------------------------
                        # 10. PAUSE
                        # ----------------------------------

                        elif current_state == AgentState.PAUSED:

                            if mouse_button_down:

                                pyautogui.mouseUp(button="left")
                                mouse_button_down = False

                            pinch_start_time = None

                            scroll_detector.reset()

                            message = "PAUSED - CHANGE GESTURE TO RESUME"
                            color = (0, 0, 255)

                        # ----------------------------------
                        # 11. SCROLL
                        # ----------------------------------

                        elif current_state == AgentState.SCROLL:

                            if mouse_button_down:

                                pyautogui.mouseUp(button="left")
                                mouse_button_down = False

                            pinch_start_time = None

                            if scroll_direction == -1:

                                pyautogui.scroll(SCROLL_AMOUNT)

                                message = "SCROLLING UP"

                            elif scroll_direction == 1:

                                pyautogui.scroll(-SCROLL_AMOUNT)

                                message = "SCROLLING DOWN"

                            else:

                                message = "SCROLL MODE - HOLD STILL"

                            color = (0, 255, 255)

                        # ----------------------------------
                        # 12. RIGHT CLICK
                        # ----------------------------------

                        elif current_state == AgentState.RIGHT_CLICK:

                            if mouse_button_down:

                                pyautogui.mouseUp(button="left")
                                mouse_button_down = False

                            pinch_start_time = None

                            screen_x, screen_y = move_cursor(hand)

                            if right_click_event:

                                pyautogui.click(button="right")

                                message = "RIGHT CLICK!"

                            else:

                                message = "RIGHT CLICK"

                            color = (255, 0, 255)

                        # ----------------------------------
                        # 13. DRAG
                        # ----------------------------------

                        elif current_state == AgentState.DRAG:

                            screen_x, screen_y = move_cursor(hand)

                            message = "DRAGGING"
                            color = (0, 255, 0)

                        # ----------------------------------
                        # 14. LEFT CLICK
                        # ----------------------------------

                        elif current_state == AgentState.LEFT_CLICK:

                            screen_x, screen_y = move_cursor(hand)

                            current_time = time.monotonic()

                            if pinch_start_time is None:

                                pinch_start_time = current_time

                            if (
                                not mouse_button_down
                                and current_time - pinch_start_time >= CLICK_DELAY
                            ):

                                pyautogui.mouseDown(button="left")
                                mouse_button_down = True

                            message = "LEFT CLICK / PINCH"
                            color = (0, 255, 255)

                        # ----------------------------------
                        # 15. MOVE
                        # ----------------------------------

                        elif current_state == AgentState.MOVE:

                            screen_x, screen_y = move_cursor(hand)

                            if mouse_button_down:

                                pyautogui.mouseUp(button="left")
                                mouse_button_down = False

                            pinch_start_time = None

                            message = "ACTIVE - MOVE MODE"
                            color = (0, 255, 0)

                        else:

                            message = "UNKNOWN STATE"
                            color = (255, 255, 255)

                        # ----------------------------------
                        # 16. UPDATE PREVIOUS GESTURE
                        # ----------------------------------

                        previous_gesture = smoothed_gesture

                        profile["controller_actions"].append(
                            (time.perf_counter() - action_start) * 1000
                        )

                    else:

                        current_state = agent.update(
                            hand_detected=False
                        )

                        prediction_smoother.reset()
                        scroll_detector.reset()

                        previous_gesture = None

                        message = "INVALID HAND FEATURES"
                        color = (0, 0, 255)

                # --------------------------------------
                # 17. NO HAND DETECTED
                # --------------------------------------

                else:

                    if mouse_button_down:

                        pyautogui.mouseUp(button="left")
                        mouse_button_down = False

                    pinch_start_time = None

                    prediction_smoother.reset()
                    scroll_detector.reset()

                    previous_gesture = None

                    smooth_x = None
                    smooth_y = None

                    last_mouse_x = None
                    last_mouse_y = None

                    current_state = agent.update(
                        hand_detected=False
                    )

                    message = "NO HAND DETECTED"
                    color = (255, 0, 0)

                # --------------------------------------
                # 18. FPS MEASUREMENT
                # --------------------------------------

                elapsed_time = time.perf_counter() - fps_start_time

                if elapsed_time >= 1.0:

                    current_fps = fps_frame_count / elapsed_time

                    fps_frame_count = 0
                    fps_start_time = time.perf_counter()

                cv2.putText(
                    frame,
                    f"FPS: {current_fps:.1f}",
                    (30, 280),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

                # --------------------------------------
                # 19. DISPLAY INFORMATION
                # --------------------------------------

                cv2.putText(
                    frame,
                    message,
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    f"Raw ML: {raw_gesture}",
                    (30, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    f"Smoothed: {smoothed_gesture}",
                    (30, 125),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    f"Confidence: {confidence:.2f}",
                    (30, 160),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    f"AGENT STATE: {current_state.value}",
                    (30, 200),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                if screen_x is not None:

                    cv2.putText(
                        frame,
                        f"Screen X: {screen_x} Y: {screen_y}",
                        (30, 240),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (255, 255, 255),
                        2
                    )

                # Draw hand landmarks
                if result.hand_landmarks:

                    height, width, _ = frame.shape

                    for point in result.hand_landmarks[0]:

                        px = int(point.x * width)
                        py = int(point.y * height)

                        cv2.circle(
                            frame,
                            (px, py),
                            5,
                            (0, 255, 0),
                            -1
                        )

                # --------------------------------------
                # 20. DISPLAY TIMING
                # --------------------------------------

                display_start = time.perf_counter()

                cv2.imshow(
                    WINDOW_NAME,
                    frame
                )

                key = cv2.waitKey(1) & 0xFF

                profile["display"].append(
                    (time.perf_counter() - display_start) * 1000
                )

                # --------------------------------------
                # 21. EMERGENCY STOP
                # --------------------------------------

                if key == 27:

                    print("EMERGENCY STOP ACTIVATED!")

                    agent.emergency_stop()

                    if mouse_button_down:

                        pyautogui.mouseUp(button="left")
                        mouse_button_down = False

                    break

                # --------------------------------------
                # 22. NORMAL EXIT
                # --------------------------------------

                elif key == ord("q"):

                    break

    except Exception as error:

        print("Error:", error)

    finally:

        if mouse_button_down:

            pyautogui.mouseUp(button="left")

        camera.release()
        cv2.destroyAllWindows()

        # ------------------------------------------
        # 23. FINAL PERFORMANCE RESULTS
        # ------------------------------------------

        total_runtime = (
            time.perf_counter() - controller_start_time
        )

        if total_runtime > 0 and total_frames > 0:

            average_fps = total_frames / total_runtime

            print("\n========== CONTROLLER PERFORMANCE ==========")
            print("Total processed frames:", total_frames)
            print(f"Total runtime: {total_runtime:.2f} seconds")
            print(f"Average FPS: {average_fps:.2f}")

        # ------------------------------------------
        # 24. DETAILED PERFORMANCE PROFILE
        # ------------------------------------------

        print("\n========== DETAILED PERFORMANCE PROFILE ==========")

        for stage, measurements in profile.items():

            if measurements:

                average = sum(measurements) / len(measurements)
                maximum = max(measurements)

                print(f"\n{stage.replace('_', ' ').title()}")
                print(f"Average time: {average:.3f} ms")
                print(f"Maximum time: {maximum:.3f} ms")
                print(f"Samples: {len(measurements)}")

            else:

                print(f"\n{stage.replace('_', ' ').title()}: No samples")

        print("\nController stopped.")
