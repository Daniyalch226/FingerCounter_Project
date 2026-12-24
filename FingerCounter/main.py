"""Finger Counter - Computer Vision Project

Show your hand(s) to the camera. The program counts the open fingers
(1 to 10 with both hands), shows the number big on the side panel,
lights up 1-2-3-...-10, and speaks the number out loud.

Keys:
    Q  = quit
    M  = voice on / off
"""

import threading
from collections import Counter, deque

import cv2
import mediapipe as mp
import numpy as np

from hand_logic import FINGERTIPS, count_fingers, finger_states

WORDS = ["ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE",
         "SIX", "SEVEN", "EIGHT", "NINE", "TEN"]

# Colours (OpenCV uses BGR order)
PANEL_BG = (38, 32, 24)        # dark charcoal blue
ACCENT = (140, 220, 60)        # fresh green
ACCENT_DARK = (70, 110, 40)
WHITE = (245, 245, 245)
GREY = (160, 160, 160)
PILL_OFF = (70, 62, 52)

PANEL_WIDTH = 360
CANVAS_HEIGHT = 900


# ---------------------------------------------------------------- voice ---
class Speaker:
    """Speaks the count using the computer's own voice (works offline)."""

    def __init__(self):
        self.enabled = True
        self._queue = deque()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def say(self, text):
        if self.enabled:
            self._queue.clear()          # only speak the latest number
            self._queue.append(text)

    def _run(self):
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty("rate", 150)
        except Exception:
            self.enabled = False         # no voice on this PC, app still runs
            return
        while True:
            if self._queue:
                text = self._queue.popleft()
                try:
                    engine.say(text)
                    engine.runAndWait()
                except Exception:
                    pass
            else:
                threading.Event().wait(0.05)


# -------------------------------------------------------------- drawing ---
def draw_hand(frame, landmarks, states):
    """Draw the hand skeleton and mark each fingertip green (up) or grey (down)."""
    h, w = frame.shape[:2]
    points = [(int(p.x * w), int(p.y * h)) for p in landmarks.landmark]

    for a, b in mp.solutions.hands.HAND_CONNECTIONS:
        cv2.line(frame, points[a], points[b], (200, 200, 200), 2, cv2.LINE_AA)
    for x, y in points:
        cv2.circle(frame, (x, y), 4, (255, 180, 60), -1, cv2.LINE_AA)

    for tip, is_up in zip(FINGERTIPS, states):
        colour = ACCENT if is_up else (110, 110, 110)
        cv2.circle(frame, points[tip], 14, colour, -1, cv2.LINE_AA)
        cv2.circle(frame, points[tip], 14, WHITE, 2, cv2.LINE_AA)
    return points


def draw_panel(height, total, hands_found, voice_on):
    """The right-side panel: big number, word, and 1..10 lights."""
    panel = np.zeros((height, PANEL_WIDTH, 3), dtype=np.uint8)
    panel[:] = PANEL_BG

    def centred(text, y, scale, colour, thickness=2):
        (tw, _), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)
        cv2.putText(panel, text, ((PANEL_WIDTH - tw) // 2, y),
                    cv2.FONT_HERSHEY_SIMPLEX, scale, colour, thickness, cv2.LINE_AA)

    centred("FINGER COUNTER", 55, 0.85, WHITE, 2)
    centred("Computer Vision Project", 85, 0.55, GREY, 1)
    cv2.line(panel, (30, 105), (PANEL_WIDTH - 30, 105), ACCENT_DARK, 2)

    if hands_found == 0:
        centred("?", 300, 5.0, GREY, 8)
        centred("Show your hand", 365, 0.8, WHITE, 2)
        centred("to the camera", 400, 0.8, WHITE, 2)
    else:
        centred(str(total), 310, 5.2, ACCENT, 10)
        centred(WORDS[total], 380, 1.3, WHITE, 3)

    # 1 to 10 lights, two rows of five
    start_y = 450
    for i in range(1, 11):
        row, col = divmod(i - 1, 5)
        cx = 55 + col * 63
        cy = start_y + row * 72
        if hands_found and i <= total:
            cv2.circle(panel, (cx, cy), 27, ACCENT, -1, cv2.LINE_AA)
            text_colour = (20, 30, 15)
        else:
            cv2.circle(panel, (cx, cy), 27, PILL_OFF, -1, cv2.LINE_AA)
            text_colour = GREY
        label = str(i)
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
        cv2.putText(panel, label, (cx - tw // 2, cy + th // 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, text_colour, 2, cv2.LINE_AA)

    centred(f"Hands detected: {hands_found}", 640, 0.7, WHITE, 2)
    centred("Both hands = count up to 10", 675, 0.55, GREY, 1)

    cv2.line(panel, (30, height - 110), (PANEL_WIDTH - 30, height - 110),
             ACCENT_DARK, 2)
    centred(f"Voice: {'ON' if voice_on else 'OFF'}   (press M)", height - 70, 0.6, WHITE, 1)
    centred("Press Q to quit", height - 38, 0.6, GREY, 1)
    return panel


# ----------------------------------------------------------------- main ---
def open_camera():
    for index in (0, 1, 2):
        cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)  # CAP_DSHOW = fast on Windows
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            return cap
        cap.release()
    return None


def main():
    cap = open_camera()
    if cap is None:
        print("Camera nahi mila. Camera connect karke dobara run karein.")
        return

    hands = mp.solutions.hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    )
    speaker = Speaker()

    window = "Finger Counter"
    cv2.namedWindow(window, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(window, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    recent_counts = deque(maxlen=9)   # smoothing: stops the number flickering
    stable_total = 0
    stable_frames = 0
    last_spoken = -1

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)    # mirror view, like looking in a mirror

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        total = 0
        hands_found = 0
        if result.multi_hand_landmarks:
            hands_found = len(result.multi_hand_landmarks)
            for landmarks in result.multi_hand_landmarks:
                points = [(p.x, p.y) for p in landmarks.landmark]
                states = finger_states(points)
                total += count_fingers(points)
                draw_hand(frame, landmarks, states)

        # Smoothed (stable) count = most common value in the last few frames
        recent_counts.append(total if hands_found else -1)
        stable_total = Counter(recent_counts).most_common(1)[0][0]
        if stable_total < 0:
            stable_total = 0
            hands_found = 0

        # Speak only when the number stays the same for a short moment
        if stable_total == last_spoken:
            stable_frames = 0
        else:
            stable_frames += 1
            if stable_frames >= 18 and hands_found:
                speaker.say(WORDS[stable_total].lower())
                last_spoken = stable_total
                stable_frames = 0

        # Camera picture on the left, panel on the right - full screen
        scale = CANVAS_HEIGHT / frame.shape[0]
        cam_width = int(frame.shape[1] * scale)
        camera_view = cv2.resize(frame, (cam_width, CANVAS_HEIGHT))
        panel = draw_panel(CANVAS_HEIGHT, stable_total, hands_found, speaker.enabled)
        canvas = np.hstack([camera_view, panel])

        cv2.imshow(window, canvas)
        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), ord("Q"), 27):       # Q or Esc
            break
        if key in (ord("m"), ord("M")):
            speaker.enabled = not speaker.enabled

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
