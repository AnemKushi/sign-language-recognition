import os
import cv2
import mediapipe as mp
import numpy as np

# ---------------- SETTINGS -----------------
DATASET_PATH = r"A:\signlanguage\sign_language_backend\dataset_landmarks_normalized"
LETTER = input("Enter letter to collect: ").upper()
SAMPLES = 100  # number per letter

os.makedirs(os.path.join(DATASET_PATH, LETTER), exist_ok=True)

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

def normalize_landmarks(landmarks):
    landmarks = np.array(landmarks).reshape(21, 3)

    wrist = landmarks[0]
    landmarks = landmarks - wrist  # make wrist origin

    max_dist = np.max(np.linalg.norm(landmarks, axis=1))
    if max_dist > 0:
        landmarks = landmarks / max_dist

    return landmarks.flatten()

cap = cv2.VideoCapture(0)
count = 0

print(f"Collecting {SAMPLES} samples for letter {LETTER}")

while count < SAMPLES:
    ret, frame = cap.read()
    if not ret:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]

        mp_drawing.draw_landmarks(
            frame,
            hand_landmarks,
            mp_hands.HAND_CONNECTIONS
        )

        landmarks = []
        for lm in hand_landmarks.landmark:
            landmarks.extend([lm.x, lm.y, lm.z])

        normalized = normalize_landmarks(landmarks)

        file_path = os.path.join(
            DATASET_PATH,
            LETTER,
            f"{LETTER}_{count}.npy"
        )

        np.save(file_path, normalized)
        count += 1

        print(f"Saved sample {count}")

    cv2.imshow("Collecting Data", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Data collection completed!")
