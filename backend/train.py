import cv2
import mediapipe as mp
import pandas as pd
import numpy as np
import os
import time
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Dense
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split

# ----------------------------
# SETTINGS
# ----------------------------
DATA_FILE = "A:\\signlanguage\\backend\\sign_data.csv"
MODEL_FILE = "asl_model.h5"
SAMPLES_PER_LETTER = 150  # not used here, just for info

# ----------------------------
# 1. LOAD DATA
# ----------------------------
df = pd.read_csv(DATA_FILE)
X = df.iloc[:, :-1].values
y = df['label'].values

le = LabelEncoder()
y = le.fit_transform(y)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# ----------------------------
# 2. TRAIN OR LOAD MODEL
# ----------------------------
if os.path.exists(MODEL_FILE):
    model = load_model(MODEL_FILE)
    print("Loaded existing model.")
else:
    model = Sequential([
        Dense(128, input_dim=63, activation='relu'),
        Dense(64, activation='relu'),
        Dense(len(le.classes_), activation='softmax')
    ])
    model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    print("Training model...")
    model.fit(X_train, y_train, epochs=50, batch_size=16, validation_data=(X_test, y_test))
    model.save(MODEL_FILE)
    print("Model trained and saved.")

# ----------------------------
# 3. REAL-TIME RECOGNITION
# ----------------------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1,
                       min_detection_confidence=0.7,
                       min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

sentence = ""  # store predicted letters forming a sentence
word = ""      # current word
last_letter = ""
cooldown = 0.5  # seconds to avoid double prediction
last_time = time.time()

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

            # Prepare landmarks for model
            landmarks = []
            for lm in hand_landmarks.landmark:
                landmarks.extend([lm.x, lm.y, lm.z])

            # Predict
            pred = model.predict(np.array([landmarks]), verbose=0)
            letter = le.inverse_transform([np.argmax(pred)])[0]

            # Add cooldown to avoid rapid repeats
            if time.time() - last_time > cooldown:
                if letter != last_letter:
                    word += letter
                    last_letter = letter
                    last_time = time.time()

    # Press SPACE to finalize current word
    key = cv2.waitKey(1)
    if key == 32:  # SPACE
        sentence += word + " "
        word = ""

    # Press BACKSPACE to remove last letter from current word
    if key == 8:
        word = word[:-1]

    # Press ESC to exit
    if key == 27:
        sentence += word
        break

    # Display predictions
    cv2.putText(frame, f"Word: {word}", (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    cv2.putText(frame, f"Sentence: {sentence}", (10, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

    cv2.imshow("ASL Real-Time Recognition", frame)

cap.release()
cv2.destroyAllWindows()
print("Final sentence:", sentence)
