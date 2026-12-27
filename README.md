# Dropping Foods

A webcam game you play with your mouth. Open it to catch the food and avoid the bombs.

**Play online:** https://tahasoylu44.github.io/Dropping_Foods/

## How to Play

- Move your head to line up your mouth with the food.
- Open your mouth to eat it.
- Eating a bomb costs one of your 3 lives.
- The game ends when you lose all lives or miss 10 foods.

## Tech Stack

- **Desktop:** Python, MediaPipe, OpenCV, Pygame
- **Web:** JavaScript, HTML Canvas, MediaPipe Tasks Vision

## Run Locally

Desktop version (Python 3.12):

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install mediapipe opencv-python pygame
python src/main.py
```

Web version:

```bash
python -m http.server --directory docs --bind localhost
```

Then open http://localhost:8000.