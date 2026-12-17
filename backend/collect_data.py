import cv2
import mediapipe as mp
import pandas as pd
import os
import time

# MediaPipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

DATA_FILE = "sign_data.csv"
SAMPLES_PER_LETTER = 150  # reduced from 300

# Create CSV if not exists
if not os.path.exists(DATA_FILE):
    df = pd.DataFrame(columns=[f"f{i}" for i in range(63)] + ["label"])
    df.to_csv(DATA_FILE, index=False)

cap = cv2.VideoCapture(0)

print(f"Press A-Z to start auto collection ({SAMPLES_PER_LETTER} samples).")
print("Press ESC to exit.")

collecting = False
current_letter = ""
count = 0

# Load CSV once at start to avoid reading every frame
if os.path.exists(DATA_FILE):
    df = pd.read_csv(DATA_FILE)
else:
    df = pd.DataFrame(columns=[f"f{i}" for i in range(63)] + ["label"])

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    # Show live collection count
    if collecting:
        cv2.putText(frame, f"Collecting {current_letter}: {count}/{SAMPLES_PER_LETTER}",
                    (10, 40), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (0, 255, 0), 2)

    cv2.imshow("Auto Data Collection", frame)
    key = cv2.waitKey(1)

    if key == 27:  # ESC to exit
        break

    # Start collection when A-Z pressed
    if 65 <= key <= 90 and not collecting:
        current_letter = chr(key)
        collecting = True
        count = 0
        print(f"Starting collection for {current_letter}...")
        time.sleep(0.5)  # short pause

    # Auto save samples
    if collecting and results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            row = []
            for lm in hand_landmarks.landmark:
                row.extend([lm.x, lm.y, lm.z])
            row.append(current_letter)

            df.loc[len(df)] = row
            count += 1

            if count >= SAMPLES_PER_LETTER:
                print(f"Finished {current_letter}")
                collecting = False
                current_letter = ""
                break

# Save all data at the end
df.to_csv(DATA_FILE, index=False)
cap.release()
cv2.destroyAllWindows()
