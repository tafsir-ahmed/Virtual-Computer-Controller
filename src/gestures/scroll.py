
from collections import deque
import math


class ScrollDetector:

    def __init__(
        self,
        activation_frames=5,
        deactivation_frames=4,
        movement_threshold=0.015,
        smoothing_window=5
    ):

        self.activation_frames = activation_frames
        self.deactivation_frames = deactivation_frames
        self.movement_threshold = movement_threshold

        self.two_fingers_active = False

        self.activation_count = 0
        self.deactivation_count = 0

        self.position_history = deque(maxlen=smoothing_window)

        self.last_direction = 0
        self.direction_hold = 0

    def distance(self, point1, point2):

        return math.sqrt(
            (point1.x - point2.x) ** 2
            + (point1.y - point2.y) ** 2
        )

    def raw_two_finger_detection(self, hand):

        wrist = hand[0]

        # Index and middle fingers extended
        index_extended = (
            self.distance(wrist, hand[8])
            > self.distance(wrist, hand[6]) * 1.12
        )

        middle_extended = (
            self.distance(wrist, hand[12])
            > self.distance(wrist, hand[10]) * 1.12
        )

        # Ring and pinky fingers folded
        ring_folded = (
            self.distance(wrist, hand[16])
            < self.distance(wrist, hand[14]) * 1.08
        )

        pinky_folded = (
            self.distance(wrist, hand[20])
            < self.distance(wrist, hand[18]) * 1.08
        )

        return (
            index_extended
            and middle_extended
            and ring_folded
            and pinky_folded
        )

    def detect_two_fingers(self, hand):

        raw_detection = self.raw_two_finger_detection(hand)

        if raw_detection:

            self.activation_count += 1
            self.deactivation_count = 0

        else:

            self.deactivation_count += 1
            self.activation_count = 0

        # Activate after consecutive detections
        if (
            not self.two_fingers_active
            and self.activation_count >= self.activation_frames
        ):

            self.two_fingers_active = True
            self.reset_movement()

        # Deactivate after consecutive detection failures
        elif (
            self.two_fingers_active
            and self.deactivation_count >= self.deactivation_frames
        ):

            self.two_fingers_active = False
            self.reset_movement()

        return self.two_fingers_active

    def reset_movement(self):

        self.position_history.clear()
        self.last_direction = 0
        self.direction_hold = 0

    def detect_scroll(self, hand):

        if not self.detect_two_fingers(hand):
            return 0

        # Average position of index and middle fingertips
        current_y = (
            hand[8].y + hand[12].y
        ) / 2

        self.position_history.append(current_y)

        # Wait until the smoothing window is full
        if len(self.position_history) < self.position_history.maxlen:
            return 0

        # Compare recent position with earlier position
        movement = (
            self.position_history[0]
            - self.position_history[-1]
        )

        # Scroll up
        if movement > self.movement_threshold:

            self.last_direction = -1
            self.direction_hold = 6
            return -1

        # Scroll down
        elif movement < -self.movement_threshold:

            self.last_direction = 1
            self.direction_hold = 6
            return 1

        # Maintain direction briefly to reduce flickering
        if self.direction_hold > 0:

            self.direction_hold -= 1
            return self.last_direction

        self.last_direction = 0
        return 0

    def reset(self):

        self.two_fingers_active = False

        self.activation_count = 0
        self.deactivation_count = 0

        self.reset_movement()
