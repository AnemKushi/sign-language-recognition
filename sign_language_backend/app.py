from smooth import stable
from normalize import normalize
from flask import Flask, request, jsonify, send_file
import cv2
import mediapipe as mp
import numpy as np
import joblib
import base64
import io
import os

# Import the new translation and TTS service
from translation_tts_service import (
    translate_and_synthesize,
    get_available_languages,
    translate_text,
    LANGUAGES
)

app = Flask(__name__)

from flask_cors import CORS
CORS(app)

# ---------------- MODEL LOAD -----------------
MODEL_PATH = r"A:\signlanguage\sign_language_backend\models\sign_model_norm.pkl"
clf = joblib.load(MODEL_PATH)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# ---------------- PREDICT ROUTE -----------------
@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json["image"]

        # Decode base64 image
        encoded_data = data.split(",")[1]
        nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)

        prediction = "-"

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]

            landmarks = []
            for lm in hand_landmarks.landmark:
                landmarks.extend([lm.x, lm.y, lm.z])

            landmarks = normalize(landmarks).reshape(1, -1)
            prediction = stable(clf.predict(landmarks)[0])

        prediction = prediction if results.multi_hand_landmarks else stable(None); return jsonify({"prediction": prediction, "hand": bool(results.multi_hand_landmarks)})

    except Exception as e:
        return jsonify({"error": str(e)})

# ============ NEW: TRANSLATION & TTS ROUTES ============

# Route 1: Get available languages
@app.route("/get-languages", methods=["GET"])
def get_languages():
    """Return list of supported languages for translation"""
    try:
        languages = get_available_languages()
        return jsonify({"success": True, "languages": languages})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


# Route 2: Translate text only
@app.route("/translate", methods=["POST"])
def translate():
    """
    Translate text to target language
    Expected JSON: {"text": "english text", "target_language": "es"}
    """
    try:
        data = request.json
        text = data.get("text", "").strip()
        target_language = data.get("target_language", "en")
        
        # Validation
        if not text:
            return jsonify({"success": False, "error": "No text provided"})
        
        # Translate
        success, translated_text = translate_text(text, target_language)
        
        if success:
            return jsonify({
                "success": True,
                "original_text": text,
                "translated_text": translated_text,
                "target_language": target_language
            })
        else:
            return jsonify({"success": False, "error": translated_text})
    
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


# Route 3: Translate + Generate Speech (returns audio bytes)
@app.route("/translate-and-speak", methods=["POST"])
def translate_and_speak():
    """
    Translate text and generate speech in one request
    Expected JSON: {"text": "english text", "target_language": "es"}
    Returns: Audio file (MP3) if Google TTS available, or base64 encoded
    """
    try:
        data = request.json
        text = data.get("text", "").strip()
        target_language = data.get("target_language", "en")
        
        # Validation
        if not text:
            return jsonify({"success": False, "error": "No text provided"})
        
        # Translate and synthesize (uses Google TTS if available, falls back to pyttsx3)
        success, result = translate_and_synthesize(text, target_language, use_google_tts=True)
        
        if success:
            # If we have audio bytes from Google TTS
            if result.get('audio_bytes'):
                # Return audio file directly
                audio_io = io.BytesIO(result['audio_bytes'])
                return send_file(
                    audio_io,
                    mimetype='audio/mpeg',
                    as_attachment=True,
                    download_name=f'speech_{target_language}.mp3'
                )
            # If we have a file path from pyttsx3
            elif result.get('audio_path'):
                if os.path.exists(result['audio_path']):
                    return send_file(
                        result['audio_path'],
                        mimetype='audio/mpeg',
                        as_attachment=True,
                        download_name=f'speech_{target_language}.mp3'
                    )
                else:
                    return jsonify({
                        "success": False,
                        "error": f"Audio file not found: {result['audio_path']}"
                    })
            else:
                return jsonify({"success": False, "error": result.get('message', 'Unknown error')})
        else:
            return jsonify({"success": False, "error": result.get("message", "Translation/TTS failed")})
    
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


# Route 4: Translate + Get Speech (returns JSON with metadata)
@app.route("/translate-and-speak-json", methods=["POST"])
def translate_and_speak_json():
    """
    Translate text to target language and generate speech audio.
    Uses gTTS for high-quality multilingual support (including Hindi).
    Expected JSON: {"text": "english text", "target_language": "es"}
    Returns: JSON with translation info and base64 encoded audio
    """
    try:
        data = request.json
        text = data.get("text", "").strip()
        target_language = data.get("target_language", "en")
        
        # Validation
        if not text:
            return jsonify({"success": False, "error": "No text provided"})
        
        # Translate and synthesize speech
        success, result = translate_and_synthesize(text, target_language, use_google_tts=False)
        
        response = {
            "success": success,
            "original_text": text,
            "translated_text": result.get('translated_text', ''),
            "language": target_language,
            "language_name": result.get('language_name', 'Unknown'),
            "message": result.get('message', '')
        }
        
        # Include audio if available
        if result.get('audio_base64') and success:
            response['audio_base64'] = result['audio_base64']
            response['audio_format'] = 'mp3'
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


# ============ SIGN LANGUAGE IMAGE GUIDE ============
@app.route("/get-sign-image/<letter>", methods=["GET"])
def get_sign_image(letter):
    """
    Serve sign language images for the alphabet guide.
    Returns the first image for each letter from the dataset.
    """
    try:
        letter = letter.upper()
        
        # Path to the letter's dataset folder
        image_path = f"A:/signlanguage/sign_language_backend/dataset_pretrained/ASL/{letter}/{letter}1.jpg"
        
        # Check if file exists
        if not os.path.exists(image_path):
            # Try alternative paths
            dataset_path = f"A:/signlanguage/sign_language_backend/dataset_pretrained/ASL/{letter}"
            if os.path.exists(dataset_path):
                # Get first image in the folder
                images = [f for f in os.listdir(dataset_path) if f.endswith(('.jpg', '.jpeg', '.png'))]
                if images:
                    image_path = os.path.join(dataset_path, sorted(images)[0])
                else:
                    return jsonify({"error": "No images found for letter"}), 404
            else:
                return jsonify({"error": "Letter not found"}), 404
        
        return send_file(image_path, mimetype='image/jpeg')
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============ END: NEW ROUTES ============

# ---------------- RUN -----------------
if __name__ == "__main__":
    app.run(debug=True)


