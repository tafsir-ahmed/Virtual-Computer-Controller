
import math


def calculate_distance(hand):
    thumb = hand[4]
    index = hand[8]

    distance = math.sqrt(
        (index.x - thumb.x) ** 2
        + (index.y - thumb.y) ** 2
    )

    return distance


def detect_pinch(hand, previous_state=False):
    distance = calculate_distance(hand)

    if previous_state:
        return distance < 0.06

    return distance < 0.04
