# Finger Counter — Computer Vision Project

Camera ke saamne haath lao, program open fingers count karega.
Ek haath = 1 se 5, dono haath = 1 se 10.
Side panel par bara number, us ka word (ONE, TWO, THREE...) aur
1 se 10 tak lights jalti hain. Number awaz mein bhi bola jata hai.

## Chalane ka tareeqa (sab se asaan)

1. ZIP file extract karo.
2. **INSTALL_AND_RUN.bat** par double click karo.
   Pehli dafa libraries install hongi (internet chahiye), thora time lagega.
3. Camera ki permission aaye to **Allow** kar do.
4. Haath camera ke saamne lao aur fingers kholo / band karo.

Agli dafa sirf **RUN.bat** double click karna hai.

## VS Code se chalana ho to

Terminal mein ye do commands:

```
py -3.10 -m pip install -r requirements.txt
py -3.10 main.py
```

## Keys

- **Q** — program band
- **M** — awaz on / off

## Best result ke liye tips

- Roshni achhi ho, haath par seedhi light pare.
- Haath camera se takreeban 40–60 cm door rakho.
- Hatheli (palm) camera ki taraf rakho.
- Peeche background saada ho to detection aur saaf hota hai.
- Fingers thori si alag alag rakho, chipka kar na rakho.

## Project kaise kaam karta hai (viva ke liye easy lines)

1. This is a computer vision project made in Python.
2. OpenCV opens the camera and reads every frame.
3. MediaPipe finds 21 points on each hand.
4. My code checks every finger: if the finger is straight, it is counted.
5. Both hands together can count from 1 to 10.
6. The number is shown on the side panel and also spoken by the computer.

## Files

- `main.py` — camera, screen design aur awaz
- `hand_logic.py` — fingers count karne ki logic
- `requirements.txt` — libraries ki list
- `INSTALL_AND_RUN.bat` — pehli dafa install + run
- `RUN.bat` — agli dafa sirf run
