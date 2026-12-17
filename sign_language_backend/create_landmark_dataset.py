import os
import cv2
import mediapipe as mp
import numpy as np

# ---------------- SETTINGS -----------------
SOURCE_PATH = r"A:\signlanguage\sign_language_backend\dataset_pretrained\ASL"
SAVE_PATH = r"A:\signlanguage\sign_language_backend\dataset_landmarks"
EXCLUDE_LETTERS = ["M", "N"]  # skip these letters
MAX_SAMPLES_PER_LETTER = 150  # limit per letter

# ---------------- INIT MEDIAPIPE -----------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=True,
    max_num_hands=1,
    min_detection_confidence=0.7
)

# Create save folder if it doesn't exist
if not os.path.exists(SAVE_PATH):
    os.makedirs(SAVE_PATH)

# ---------------- PROCESS LETTERS -----------------
for letter in os.listdir(SOURCE_PATH):
    if letter in EXCLUDE_LETTERS:
        print(f"Skipping {letter}")
        continue

    folder = os.path.join(SOURCE_PATH, letter)
    save_folder = os.path.join(SAVE_PATH, letter)
    if not os.path.exists(save_folder):
        os.makedirs(save_folder)

    # Take only first N images per letter
    img_files = [f for f in os.listdir(folder) if f.lower().endswith((".jpg", ".png"))]
    img_files = img_files[:MAX_SAMPLES_PER_LETTER]

    print(f"Processing {letter}: {len(img_files)} images")

    for img_file in img_files:
        img_path = os.path.join(folder, img_file)
        img = cv2.imread(img_path)
        if img is None:
            continue

        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(img_rgb)

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            landmarks = []
            for lm in hand_landmarks.landmark:
                landmarks.extend([lm.x, lm.y, lm.z])

            # Save landmarks as .npy
            save_file = os.path.join(save_folder, img_file.split(".")[0] + ".npy")
            np.save(save_file, np.array(landmarks))

print("Landmark dataset creation completed!")
