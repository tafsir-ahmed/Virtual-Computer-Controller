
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
        return distance < 0.08

    else:
        return distance < 0.06


# ------------------------------------------
# RIGHT-CLICK PINCH
# ------------------------------------------

def calculate_middle_pinch_distance(hand):

    thumb = hand[4]
    middle = hand[12]

    distance = math.sqrt(
        (middle.x - thumb.x) ** 2
        + (middle.y - thumb.y) ** 2
    )

    return distance


def detect_middle_pinch(hand, previous_state=False):

    distance = calculate_middle_pinch_distance(hand)

    if previous_state:
        return distance < 0.08

    else:
        return distance < 0.06
