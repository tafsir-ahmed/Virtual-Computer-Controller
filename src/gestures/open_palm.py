
def detect_open_palm(hand):
    finger_tips = [8, 12, 16, 20]
    finger_pips = [6, 10, 14, 18]

    extended_fingers = 0

    for tip, pip in zip(finger_tips, finger_pips):
        if hand[tip].y < hand[pip].y:
            extended_fingers += 1

    return extended_fingers == 4


def update_pause_state(
    is_open_palm,
    previous_open_palm,
    is_paused
):
    """
    Toggle pause only when an open palm first appears.
    """

    if is_open_palm and not previous_open_palm:
        is_paused = not is_paused

    return is_paused, is_open_palm
