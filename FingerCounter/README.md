# Finger Counter — Computer Vision Project

A real-time computer vision application that counts open fingers through a
webcam. One hand counts from 1 to 5, and both hands together count up to 10.

The side panel shows the count as a large number, its word (ONE, TWO,
THREE...), and 1–10 indicator lights. The count is also spoken aloud using
text-to-speech.

## How to Run (Easiest Way)

1. Extract the ZIP file.
2. Double-click **INSTALL_AND_RUN.bat**.
   The required libraries will be installed on the first run (internet
   connection required). This may take a few minutes.
3. Allow camera access if Windows asks for permission.
4. Show your hand(s) to the camera and open or close your fingers.

After the first run, simply double-click **RUN.bat** to start the project.

## How to Run in VS Code

Open the **FingerCounter** folder in VS Code, open the terminal
(**Terminal → New Terminal**), and run:

```
py -3.10 -m pip install -r requirements.txt
py -3.10 main.py
```

The install command is only needed the first time. After that, only the
second command is required. Use Python 3.10 for this project.

## Controls

- **Q** — Quit the program
- **M** — Turn voice output on / off

## Tips for Best Results

- Use good lighting, with light falling directly on your hands.
- Keep your hands about 40–60 cm away from the camera.
- Face your palm towards the camera.
- A plain background improves detection quality.
- Keep your fingers slightly apart instead of pressed together.

## How It Works

1. This is a computer vision project built with Python.
2. OpenCV opens the camera and reads every frame.
3. MediaPipe detects 21 landmark points on each hand.
4. Custom logic checks every finger: if the finger is straight, it is
   counted as open.
5. Both hands together can count from 1 to 10.
6. The number is displayed on the side panel and spoken aloud.

## Tech Stack

- Python 3.10
- OpenCV — camera input and display
- MediaPipe — hand landmark detection
- pyttsx3 — voice output

## Project Files

- `main.py` — camera handling, interface, and voice output
- `hand_logic.py` — finger counting logic
- `requirements.txt` — list of required libraries
- `INSTALL_AND_RUN.bat` — install libraries and run (first time)
- `RUN.bat` — run the project (after installation)
