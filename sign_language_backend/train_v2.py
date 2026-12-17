import os
from collections import Counter
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from normalize import normalize

base = os.path.dirname(os.path.abspath(__file__))
X, y = [], []
for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    folder = os.path.join(base, "dataset", letter)
    if not os.path.isdir(folder):
        continue
    for f in os.listdir(folder):
        if f.endswith(".npy"):
            d = np.load(os.path.join(folder, f)).flatten()
            if d.size == 63:
                X.append(d)
                y.append(letter)

print("Samples per letter:", dict(Counter(y)))
print("Total:", len(y))

def run(name, data):
    a, b, c, d = train_test_split(data, y, test_size=0.2, random_state=42, stratify=y)
    m = RandomForestClassifier(n_estimators=150, random_state=42).fit(a, c)
    print(f"{name}: {accuracy_score(d, m.predict(b)) * 100:.2f}%")
    return m

run("OLD (no normalization)", np.array(X))
model = run("NEW (normalized)", np.array([normalize(x) for x in X]))
joblib.dump(model, os.path.join(base, "models", "sign_model_norm.pkl"))
print("Saved: models/sign_model_norm.pkl")
