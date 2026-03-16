"""
Gesture Controlled Endless Runner Game
======================================
Day 16 of 100 Days of Build with Piyush Challenge 🚀
"""

import cv2
import mediapipe as mp
import numpy as np
import random
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# --- 1. Initialize MediaPipe Tasks API ---
# We use the new Tasks API because legacy `solutions.hands` is missing in Python 3.13 MediaPipe
base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=1,
    min_hand_detection_confidence=0.75,
    min_hand_presence_confidence=0.75,
    min_tracking_confidence=0.75
)
detector = vision.HandLandmarker.create_from_options(options)

# --- 2. Game State Variables ---
GROUND_Y = 550
CHAR_W = 50
CHAR_H = 60
char_y = GROUND_Y - CHAR_H
char_vy = 0
GRAVITY = 1.3
JUMP_POWER = -21
IS_JUMPING = False

# Variables to track hand movement accurately
prev_hand_y = None
hand_y = None

obstacles = []
game_speed = 10
score = 0
game_over = False
frame_count = 0

def reset_game():
    """Resets the game state variables after Game Over."""
    global char_y, char_vy, IS_JUMPING, obstacles, game_speed, score, game_over, frame_count
    char_y = GROUND_Y - CHAR_H
    char_vy = 0
    IS_JUMPING = False
    obstacles = []
    game_speed = 10
    score = 0
    game_over = False
    frame_count = 0

# --- 3. Animation Generators ---
def draw_dragon(img, x, y, frame_cnt):
    """Draws our running character and animates its legs."""
    body_color = (0, 165, 255) # Orange body
    eye_color = (255, 255, 255)
    pupil_color = (0, 0, 0)
    
    # Body
    cv2.rectangle(img, (int(x), int(y)), (int(x + CHAR_W), int(y + CHAR_H - 10)), body_color, cv2.FILLED)
    # Eye
    cv2.circle(img, (int(x + CHAR_W - 12), int(y + 12)), 6, eye_color, cv2.FILLED)
    cv2.circle(img, (int(x + CHAR_W - 10), int(y + 12)), 3, pupil_color, cv2.FILLED)
    
    # Handle Leg Animation
    if IS_JUMPING:
        leg1 = 0
        leg2 = 10
    else:
        # Oscillate legs for running effect
        leg1 = 0 if (frame_cnt // 4) % 2 == 0 else 10
        leg2 = 10 if (frame_cnt // 4) % 2 == 0 else 0
        
    cv2.rectangle(img, (int(x + 10), int(y + CHAR_H - 10)), (int(x + 20), int(y + CHAR_H - 10 + leg1)), body_color, cv2.FILLED)
    cv2.rectangle(img, (int(x + CHAR_W - 20), int(y + CHAR_H - 10)), (int(x + CHAR_W - 10), int(y + CHAR_H - 10 + leg2)), body_color, cv2.FILLED)

def draw_obstacle(img, x, y, w, h):
    """Draws cactus-like objects."""
    color = (0, 200, 0)
    cv2.rectangle(img, (int(x), int(y)), (int(x + w), int(y + h)), color, cv2.FILLED)
    cv2.rectangle(img, (int(x), int(y)), (int(x + 5), int(y + h)), (100, 255, 100), cv2.FILLED)

# --- 4. Main Game Loop ---
cap = cv2.VideoCapture(0)
cv2.namedWindow('Gesture Runner', cv2.WINDOW_NORMAL)
cv2.resizeWindow('Gesture Runner', 1280, 720)

print("Starting Gesture Runner...")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break
        
    # Fullscreen Mirror view
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    
    # Dynamically place ground based on window height
    GROUND_Y = int(h * 0.8)
    if char_y > GROUND_Y - CHAR_H and not IS_JUMPING:
        char_y = GROUND_Y - CHAR_H
    
    # Hand Processing
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
    detection_result = detector.detect(mp_image)
    
    # Draw dynamic threshold area (visual guide to jump)
    guide_y = int(h * 0.45)
    cv2.line(frame, (0, guide_y), (w, guide_y), (200, 200, 200), 2, cv2.LINE_AA)
    cv2.putText(frame, "Raise Hand Above Line to JUMP!", (20, guide_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 255, 200), 2)
    
    current_hand_y = None
    if detection_result.hand_landmarks:
        hand_landmarks = detection_result.hand_landmarks[0]
        # Use Index Finger Tip for more pronounced movement instead of wrist/MCP
        lm = hand_landmarks[8]
        cx, cy = int(lm.x * w), int(lm.y * h)
        # Highlight Detected Hand Point
        cv2.circle(frame, (cx, cy), 15, (255, 0, 255), cv2.FILLED)
        cv2.circle(frame, (cx, cy), 10, (255, 255, 255), 2)
        current_hand_y = cy
        
    char_x = 150 # Fixed character X alignment

    if not game_over:
        frame_count += 1
        
        # Physics Engine & Jump Detection
        # Check if the hand is raised clearly above the guide line
        if current_hand_y is not None and current_hand_y < guide_y:
            if not IS_JUMPING:
                char_vy = JUMP_POWER
                IS_JUMPING = True
            
        char_vy += GRAVITY
        char_y += char_vy
        
        if char_y >= GROUND_Y - CHAR_H:
            char_y = GROUND_Y - CHAR_H
            char_vy = 0
            IS_JUMPING = False
            
        # Obstacle Generation
        spawn_rate = max(30, int(80 - game_speed * 1.5))
        if frame_count % spawn_rate == 0:
            obs_w = random.randint(30, 50)
            obs_h = random.randint(50, 80)
            obstacles.append({'x': w, 'y': GROUND_Y - obs_h, 'w': obs_w, 'h': obs_h})
            
        # Move obstacles left
        for obs in obstacles:
            obs['x'] -= game_speed
            
        # Delete old offscreen obstacles
        obstacles = [o for o in obstacles if o['x'] + o['w'] > 0]
        
        # Collision System
        for obs in obstacles:
            ox, oy, ow, oh = obs['x'], obs['y'], obs['w'], obs['h']
            
            # Make the hitboxes slightly smaller than the visual blocks (forgiveness factor)
            # Character hitbox offsets
            cx_min, cx_max = char_x + 10, char_x + CHAR_W - 10
            cy_min, cy_max = char_y + 10, char_y + CHAR_H - 5
            
            # Obstacle hitbox offsets
            ox_min, ox_max = ox + 5, ox + ow - 5
            oy_min, oy_max = oy + 5, oy + oh
            
            if (cx_min < ox_max and cx_max > ox_min and 
                cy_min < oy_max and cy_max > oy_min):
                game_over = True
                
        # Progression
        score += 1
        if score % 200 == 0:
            game_speed += 1

    # --- Video Frame Drawing Sequence ---
    # 1. Ground
    cv2.rectangle(frame, (0, GROUND_Y), (w, h), (70, 70, 70), cv2.FILLED)
    cv2.rectangle(frame, (0, GROUND_Y), (w, GROUND_Y + 10), (100, 255, 100), cv2.FILLED)
    
    # 2. Render Obstacles
    for obs in obstacles:
        draw_obstacle(frame, obs['x'], obs['y'], obs['w'], obs['h'])
        
    # 3. Render Character
    draw_dragon(frame, char_x, char_y, frame_count)
    
    # 4. Render Dashboard
    cv2.rectangle(frame, (w - 220, 20), (w - 20, 80), (0, 0, 0), cv2.FILLED)
    cv2.putText(frame, f"Score: {score}", (w - 200, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 3)
    cv2.putText(frame, f"Speed: {game_speed}", (w - 200, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    
    # 5. Game Over Sequence Overlay
    if game_over:
        cv2.rectangle(frame, (w//2 - 250, h//2 - 150), (w//2 + 250, h//2 + 100), (40, 40, 40), cv2.FILLED)
        cv2.rectangle(frame, (w//2 - 250, h//2 - 150), (w//2 + 250, h//2 + 100), (255, 255, 255), 3)
        cv2.putText(frame, "GAME OVER!", (w//2 - 160, h//2 - 50), cv2.FONT_HERSHEY_DUPLEX, 1.8, (0, 0, 255), 4)
        cv2.putText(frame, f"Final Score: {score}", (w//2 - 120, h//2 + 20), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 0), 3)
        cv2.putText(frame, "Press 'R' to Restart or 'Q' to Quit", (w//2 - 200, h//2 + 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)
        
    cv2.imshow('Gesture Runner', frame)
    
    # Keyboard Controls
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    if key == ord('r') and game_over:
        reset_game()

cap.release()
cv2.destroyAllWindows()
