
import cv2
import mediapipe as mp
import pyautogui
import time

from src.gestures.pinch import (
    calculate_distance,
    detect_pinch,
    detect_middle_pinch
)

from src.gestures.open_palm import (
    detect_open_palm,
    update_pause_state
)

from src.gestures.scroll import ScrollDetector

from src.controller.state_machine import (
    StateMachine,
    AgentState
)


# --------------------------------------------------
# 1. SETTINGS
# --------------------------------------------------

MODEL_PATH = "models/hand_landmarker.task"

SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()

SMOOTHING = 0.20
MOVEMENT_GAIN = 0.75
CLICK_DELAY = 0.08

SCROLL_AMOUNT = 3

WINDOW_NAME = "Hand Gesture Mouse Controller"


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
    num_hands=1
)


# --------------------------------------------------
# 3. CONTROLLER VARIABLES
# --------------------------------------------------

camera = cv2.VideoCapture(0)

agent = StateMachine()
scroll_detector = ScrollDetector()

is_paused = False
previous_open_palm = False

is_pinching = False
is_right_pinching = False
mouse_button_down = False

pinch_start_time = None

smooth_x = None
smooth_y = None

last_mouse_x = None
last_mouse_y = None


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
# 5. START CAMERA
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

            print("Hand Gesture Mouse Controller Started!")
            print("---------------------------------------")
            print("Index finger: Move cursor")
            print("Thumb + Index: Left click / Drag")
            print("Thumb + Middle: Right click")
            print("Open palm: Pause / Resume")
            print("Two fingers: Scroll")
            print("ESC: Emergency stop")
            print("Q: Normal exit")
            print("---------------------------------------")

            # ------------------------------------------
            # 6. MAIN LOOP
            # ------------------------------------------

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

                screen_x = None
                screen_y = None

                distance = 0.0
                scroll_direction = 0

                scroll_candidate = False
                right_click_event = False

                # --------------------------------------
                # 7. PERCEPTION: DETECT HAND
                # --------------------------------------

                if result.hand_landmarks:

                    hand = result.hand_landmarks[0]

                    distance = calculate_distance(hand)

                    # Detect open palm
                    open_palm = detect_open_palm(hand)

                    was_paused = is_paused

                    is_paused, previous_open_palm = update_pause_state(
                        open_palm,
                        previous_open_palm,
                        is_paused
                    )

                    # Handle pause transition
                    if not was_paused and is_paused:

                        is_pinching = False
                        is_right_pinching = False
                        pinch_start_time = None

                        scroll_detector.reset()

                    # ----------------------------------
                    # 8. DETECT GESTURES
                    # ----------------------------------

                    if not is_paused:

                        if was_paused:

                            scroll_detector.reset()

                            is_pinching = False
                            is_right_pinching = False
                            pinch_start_time = None

                        else:

                            scroll_direction = scroll_detector.detect_scroll(hand)

                        # Scroll activation or active scrolling
                        scroll_candidate = (
                            scroll_detector.two_fingers_active
                            or scroll_detector.activation_count > 0
                        )

                        if scroll_candidate:

                            is_pinching = False
                            is_right_pinching = False
                            pinch_start_time = None

                        else:

                            # Right-click gesture
                            previous_right_pinch = is_right_pinching

                            is_right_pinching = detect_middle_pinch(
                                hand,
                                is_right_pinching
                            )

                            right_click_event = (
                                previous_right_pinch
                                and not is_right_pinching
                            )

                            if is_right_pinching or right_click_event:

                                is_pinching = False
                                pinch_start_time = None

                            else:

                                # Left-click gesture
                                is_pinching = detect_pinch(
                                    hand,
                                    is_pinching
                                )

                    else:

                        is_pinching = False
                        is_right_pinching = False
                        pinch_start_time = None

                        scroll_detector.reset()

                    # ----------------------------------
                    # 9. FSM: SELECT CURRENT STATE
                    # ----------------------------------

                    current_state = agent.update(
                        hand_detected=True,
                        is_paused=is_paused,
                        scroll_active=scroll_candidate,
                        right_click_event=right_click_event,
                        is_pinching=is_pinching,
                        mouse_button_down=(
                            mouse_button_down and is_pinching
                        )
                    )

                    # ----------------------------------
                    # 10. ACTION EXECUTION
                    # ----------------------------------

                    if current_state == AgentState.PAUSED:

                        if mouse_button_down:
                            pyautogui.mouseUp(button="left")
                            mouse_button_down = False

                        message = "PAUSED - SHOW OPEN PALM TO RESUME"
                        color = (0, 0, 255)

                    elif current_state == AgentState.SCROLL:

                        if mouse_button_down:
                            pyautogui.mouseUp(button="left")
                            mouse_button_down = False

                        if scroll_detector.two_fingers_active:

                            if scroll_direction == -1:

                                pyautogui.scroll(SCROLL_AMOUNT)

                                message = "SCROLLING UP"

                            elif scroll_direction == 1:

                                pyautogui.scroll(-SCROLL_AMOUNT)

                                message = "SCROLLING DOWN"

                            else:

                                message = "SCROLL MODE - HOLD STILL"

                        else:

                            message = "ACTIVATING SCROLL"

                        color = (0, 255, 255)

                    elif current_state == AgentState.RIGHT_CLICK:

                        if mouse_button_down:
                            pyautogui.mouseUp(button="left")
                            mouse_button_down = False

                        screen_x, screen_y = move_cursor(hand)

                        if right_click_event:

                            pyautogui.click(button="right")

                            message = "RIGHT CLICK!"

                        else:

                            message = "RIGHT CLICK"

                        color = (255, 0, 255)

                    elif current_state == AgentState.DRAG:

                        screen_x, screen_y = move_cursor(hand)

                        message = "DRAGGING"
                        color = (0, 255, 0)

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

                    elif current_state == AgentState.MOVE:

                        screen_x, screen_y = move_cursor(hand)

                        # Release left button when pinch ends
                        if mouse_button_down:

                            pyautogui.mouseUp(button="left")
                            mouse_button_down = False

                        if not is_pinching:
                            pinch_start_time = None

                        message = "ACTIVE - MOVE MODE"
                        color = (0, 255, 0)

                    else:

                        message = "UNKNOWN STATE"
                        color = (255, 255, 255)

                    # ----------------------------------
                    # 11. DISPLAY INFORMATION
                    # ----------------------------------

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
                        f"Distance: {distance:.3f}",
                        (30, 90),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (255, 255, 0),
                        2
                    )

                    if screen_x is not None:

                        cv2.putText(
                            frame,
                            f"Screen X: {screen_x} Y: {screen_y}",
                            (30, 130),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (255, 255, 255),
                            2
                        )

                    # Draw hand landmarks
                    height, width, _ = frame.shape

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

                # --------------------------------------
                # 12. NO HAND DETECTED
                # --------------------------------------

                else:

                    is_pinching = False
                    is_right_pinching = False
                    pinch_start_time = None
                    previous_open_palm = False

                    scroll_detector.reset()

                    if mouse_button_down:

                        pyautogui.mouseUp(button="left")
                        mouse_button_down = False

                    smooth_x = None
                    smooth_y = None

                    last_mouse_x = None
                    last_mouse_y = None

                    current_state = agent.update(
                        hand_detected=False
                    )

                    message = "NO HAND DETECTED"
                    color = (255, 0, 0)

                    cv2.putText(
                        frame,
                        message,
                        (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        color,
                        2
                    )

                # --------------------------------------
                # 13. DISPLAY FSM STATE
                # --------------------------------------

                cv2.putText(
                    frame,
                    f"AGENT STATE: {current_state.value}",
                    (30, 170),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                # --------------------------------------
                # 14. DISPLAY CAMERA
                # --------------------------------------

                cv2.imshow(
                    WINDOW_NAME,
                    frame
                )

                key = cv2.waitKey(1) & 0xFF

                # Emergency stop
                if key == 27:

                    print("EMERGENCY STOP ACTIVATED!")

                    agent.emergency_stop()

                    if mouse_button_down:
                        pyautogui.mouseUp(button="left")
                        mouse_button_down = False

                    break

                # Normal exit
                elif key == ord("q"):

                    break

    except Exception as error:

        print("Error:", error)

    finally:

        if mouse_button_down:
            pyautogui.mouseUp(button="left")

        camera.release()
        cv2.destroyAllWindows()

        print("Controller stopped.")
