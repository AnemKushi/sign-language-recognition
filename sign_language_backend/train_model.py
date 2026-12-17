import os
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib

# ---------------- PATHS -----------------
DATASET_PATH = r"A:\signlanguage\sign_language_backend\dataset"
MODEL_PATH = r"A:\signlanguage\sign_language_backend\models\sign_model_full.pkl"

# ---------------- LETTERS -----------------
# All 26 letters
letters = [chr(i) for i in range(65, 91)]

X = []
y = []

print("Loading landmark dataset...")

for letter in letters:
    folder = os.path.join(DATASET_PATH, letter)

    if not os.path.exists(folder):
        print(f"Skipping {letter}, folder not found")
        continue

    for file in os.listdir(folder):
        if file.endswith(".npy"):
            data = np.load(os.path.join(folder, file))
            X.append(data)
            y.append(letter)

X = np.array(X)
y = np.array(y)

print(f"Total samples loaded: {len(y)}")
print(f"Feature shape: {X.shape}")

# ---------------- TRAIN TEST SPLIT -----------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# ---------------- TRAIN -----------------
clf = RandomForestClassifier(
    n_estimators=150,
    random_state=42
)

print("Training model...")
clf.fit(X_train, y_train)

# ---------------- EVALUATE -----------------
y_pred = clf.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"Test Accuracy: {accuracy*100:.2f}%")

# ---------------- SAVE -----------------
os.makedirs("models", exist_ok=True)
joblib.dump(clf, MODEL_PATH)

print(f"Model saved to {MODEL_PATH}")
