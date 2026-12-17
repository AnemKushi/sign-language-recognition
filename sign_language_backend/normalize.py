import numpy as np

def normalize(landmarks):
    p = np.array(landmarks, dtype=float).reshape(21, 3)
    p = p - p[0]
    size = np.linalg.norm(p[:, :2], axis=1).max()
    if size > 0:
        p = p / size
    return p.flatten()
