import cv2
from utils.mediapipe_extractor import HandLandmarkExtractor

extractor = HandLandmarkExtractor()
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    landmarks = extractor.extract_landmarks(frame)

    if landmarks is not None:
        print("Landmarks shape:", landmarks.shape)

    frame = extractor.draw_landmarks(frame)
    cv2.imshow("Hand Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
