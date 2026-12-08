
from enum import Enum


class AgentState(Enum):

    NO_HAND = "NO HAND"

    # Existing mouse-control states
    MOVE = "MOVE"
    LEFT_CLICK = "LEFT CLICK"
    DRAG = "DRAG"
    RIGHT_CLICK = "RIGHT CLICK"
    SCROLL = "SCROLL"
    PAUSED = "PAUSED"
    EMERGENCY_STOP = "EMERGENCY STOP"

    # New application-control states
    OPEN_NOTEPAD = "OPEN NOTEPAD"
    OPEN_CALCULATOR = "OPEN CALCULATOR"
    OPEN_FILE_EXPLORER = "OPEN FILE EXPLORER"
    CLOSE_APP = "CLOSE APP"


class StateMachine:

    def __init__(self):
        self.current_state = AgentState.NO_HAND

    def update(
        self,
        hand_detected=False,
        is_paused=False,
        scroll_active=False,
        right_click_event=False,
        is_pinching=False,
        mouse_button_down=False,
        predicted_gesture=None
    ):

        # Emergency stop has the highest priority
        if self.current_state == AgentState.EMERGENCY_STOP:
            return self.current_state

        # No hand detected
        if not hand_detected:
            self.current_state = AgentState.NO_HAND
            return self.current_state

        # ML-based gesture recognition
        if predicted_gesture is not None:

            gesture_states = {
                "MOVE": AgentState.MOVE,
                "LEFT_CLICK": AgentState.LEFT_CLICK,
                "RIGHT_CLICK": AgentState.RIGHT_CLICK,
                "SCROLL": AgentState.SCROLL,
                "PAUSE": AgentState.PAUSED,

                "OPEN_NOTEPAD": AgentState.OPEN_NOTEPAD,
                "OPEN_CALCULATOR": AgentState.OPEN_CALCULATOR,
                "OPEN_FILE_EXPLORER": AgentState.OPEN_FILE_EXPLORER,
                "CLOSE_APP": AgentState.CLOSE_APP
            }

            if predicted_gesture not in gesture_states:
                raise ValueError(
                    f"Unknown predicted gesture: {predicted_gesture}"
                )

            # A held left mouse button means dragging
            if (
                predicted_gesture == "LEFT_CLICK"
                and mouse_button_down
            ):
                self.current_state = AgentState.DRAG

            else:
                self.current_state = gesture_states[predicted_gesture]

            return self.current_state

        # Original rule-based recognition
        if is_paused:
            self.current_state = AgentState.PAUSED

        elif scroll_active:
            self.current_state = AgentState.SCROLL

        elif right_click_event:
            self.current_state = AgentState.RIGHT_CLICK

        elif mouse_button_down:
            self.current_state = AgentState.DRAG

        elif is_pinching:
            self.current_state = AgentState.LEFT_CLICK

        else:
            self.current_state = AgentState.MOVE

        return self.current_state

    def emergency_stop(self):
        self.current_state = AgentState.EMERGENCY_STOP
        return self.current_state
