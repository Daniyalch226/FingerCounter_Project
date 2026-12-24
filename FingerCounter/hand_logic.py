"""Finger counting logic.

MediaPipe gives 21 points (landmarks) for one hand.
This file only uses those points, so it can be tested without a camera.

Landmark numbers:
    0        = wrist
    1,2,3,4  = thumb   (4 is the tip)
    5,6,7,8  = index   (8 is the tip)
    9,10,11,12   = middle
    13,14,15,16  = ring
    17,18,19,20  = pinky (small finger)
"""

import math

# (name, base joint, middle joint, tip)
FINGERS = [
    ("Index", 5, 6, 8),
    ("Middle", 9, 10, 12),
    ("Ring", 13, 14, 16),
    ("Pinky", 17, 18, 20),
]

FINGER_NAMES = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
FINGERTIPS = [4, 8, 12, 16, 20]


def _distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _angle(a, b, c):
    """Angle at point b, in degrees. Straight finger = close to 180."""
    v1 = (a[0] - b[0], a[1] - b[1])
    v2 = (c[0] - b[0], c[1] - b[1])
    len1 = math.hypot(*v1)
    len2 = math.hypot(*v2)
    if len1 == 0 or len2 == 0:
        return 0.0
    cos_value = (v1[0] * v2[0] + v1[1] * v2[1]) / (len1 * len2)
    cos_value = max(-1.0, min(1.0, cos_value))
    return math.degrees(math.acos(cos_value))


def finger_states(points):
    """points: list of 21 (x, y) tuples. Returns [thumb, index, middle, ring, pinky]
    where True means the finger is open / up."""
    states = []

    # --- Thumb ---
    # Open thumb: almost straight AND its tip is far from the pinky side
    # of the palm. A thumb folded across the palm fails the second test.
    thumb_angle = _angle(points[2], points[3], points[4])
    tip_far = _distance(points[4], points[17]) > _distance(points[3], points[17]) * 1.05
    states.append(thumb_angle > 140 and tip_far)

    # --- Other four fingers ---
    # Open finger: almost straight AND tip is farther from the wrist
    # than its middle joint. This works even if the hand is rotated.
    wrist = points[0]
    for _name, base, middle, tip in FINGERS:
        angle = _angle(points[base], points[middle], points[tip])
        tip_far = _distance(points[tip], wrist) > _distance(points[middle], wrist)
        states.append(angle > 145 and tip_far)

    return states


def count_fingers(points):
    """How many fingers are up on one hand (0 to 5)."""
    return sum(finger_states(points))
