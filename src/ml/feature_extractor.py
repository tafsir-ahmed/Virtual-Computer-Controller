
import numpy as np


def extract_features(hand):

    # Convert 21 MediaPipe landmarks into a NumPy array.
    landmarks = np.array([
        [point.x, point.y, point.z]
        for point in hand
    ], dtype=float)

    # Move the wrist (landmark 0) to the origin.
    landmarks = landmarks - landmarks[0]

    # Normalize according to hand size.
    scale = np.max(
        np.linalg.norm(landmarks, axis=1)
    )

    if scale == 0:
        return None

    landmarks = landmarks / scale

    # Return 21 landmarks × 3 coordinates = 63 features.
    return landmarks.flatten()
