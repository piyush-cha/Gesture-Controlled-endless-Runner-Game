# Gesture Controlled Endless Runner Game

A Python-based endless runner game controlled by hand gestures using your webcam! Build for Day 16 of the 100 Days of Build with Piyush Challenge.

## Features
- **Hands-Free Control:** Jump by flicking your index finger up in front of your webcam.
- **Computer Vision:** Powered by MediaPipe Tasks API for accurate, real-time hand landmark detection.
- **Physics Engine:** Custom gravity and velocity calculations for a smooth jumping arc. 
- **Endless Gameplay:** Procedurally generated terrain and obstacles that speed up as your score increases.

## Requirements
To play this game, you need a webcam and the following Python libraries:
- `opencv-python`
- `mediapipe`
- `numpy`

## Installation
1. Clone this repository
2. Install the necessary libraries using pip:
   ```bash
   pip install opencv-python mediapipe numpy
   ```
3. Run the game:
   ```bash
   python main.py
   ```

## Controls
- **Jump:** Raise your index finger above the on-screen threshold line.
- **Restart (Game Over):** Press the `R` key.
- **Quit:** Press the `Q` key.
