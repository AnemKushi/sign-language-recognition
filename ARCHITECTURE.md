# 🏗️ Architecture & Data Flow Documentation

## System Architecture

### High-Level Flow
```
┌─────────────────────────────────────────────────────────────────┐
│                        SIGN LANGUAGE SYSTEM                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐      ┌──────────────┐      ┌─────────────┐   │
│  │   FRONTEND   │◄────►│   BACKEND    │◄────►│  EXTERNAL   │   │
│  │  (React/JS)  │      │  (Flask/Py)  │      │   APIs      │   │
│  └──────────────┘      └──────────────┘      └─────────────┘   │
│        │                     │                      │            │
│        │                     │                      │            │
│    • Camera              • Model               • Google         │
│    • UI Display          Prediction           Translate API    │
│    • User Inputs         • Translation       • Google TTS API  │
│    • Audio Playback      • Audio Gen         • pyttsx3         │
│                                              (Fallback)        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Detailed Data Flow: Sign → Speech

### Step 1: Sign Detection → Letter
```
User Signs → Webcam
    ↓
Frontend: Capture frame (500ms interval)
    ↓
Convert to Base64
    ↓
Send to Backend: POST /predict
    ↓
Backend:
  • Decode Base64 image
  • Process with MediaPipe (hand landmarks)
  • Extract 63 landmark features (21 joints × 3 coords)
  • Run through trained model (sign_model_full.pkl)
  • Return predicted letter
    ↓
Frontend: Receive letter prediction
    ↓
Apply Stability Logic (same letter detected 3+ times)
    ↓
Add Letter to Sentence
```

### Step 2: Sentence → Translation
```
User clicks "Translate & Speak"
    ↓
Frontend sends: POST /translate-and-speak-json
  {
    "text": "HELLO",
    "target_language": "es"
  }
    ↓
Backend Translation Service:
  1. Validate input (not empty, language supported)
  2. Call Google Translate API
     - If available: Use Google Cloud Translation
     - If unavailable: Return original text (warning logged)
  3. Return translated text: "HOLA"
```

### Step 3: Translation → Speech Generation
```
Translated text ready: "HOLA"
    ↓
Backend Check TTS Service:
    ↓
Option A: Google Cloud TTS Available?
  1. Create SynthesisInput with text
  2. Set VoiceSelectionParams (language: es-ES)
  3. Set AudioConfig (format: MP3)
  4. Call synthesize_speech()
  5. Return audio_bytes (MP3)
    ↓
Option B: Google TTS Unavailable?
  1. Fall back to pyttsx3 (offline)
  2. Generate local MP3 file
  3. Return file path
    ↓
Backend returns to Frontend:
  {
    "success": true,
    "translated_text": "HOLA",
    "audio_base64": "...",
    "language_name": "Spanish"
  }
```

### Step 4: Audio Playback
```
Frontend receives audio_base64
    ↓
Frontend: Decode Base64 to Blob
    ↓
Create Object URL from Blob
    ↓
Frontend: Set audio element source
    ↓
Auto-play audio (or user clicks "Play Audio")
    ↓
User hears translated text in selected language
```

---

## Module Breakdown

### Frontend (React) - `CommunicationPage.jsx`

#### State Variables
```javascript
// Camera & Detection
webcamOn              // Boolean: camera status
detectedText          // String: current frame prediction
sentence              // String: accumulated letters
stablePrediction      // String: last stable letter
stableCount           // Number: consecutive stable detections
cooldown              // Boolean: prevent spam

// Translation & TTS (NEW)
availableLanguages    // Object: {code: name, ...}
selectedLanguage      // String: target language code
translatedText        // String: translated sentence
isTranslating         // Boolean: processing status
isSpeaking            // Boolean: audio playing
statusMessage         // String: UI feedback
audioUrl              // String: blob URL for audio
errorMessage          // String: error display
```

#### Functions
```javascript
// Existing
handleStartCam()      // Start webcam
handleStopCam()       // Stop webcam
captureFrame()        // Send frame to backend
handleClear()         // Clear sentence

// New
handleTranslateOnly() // Translate without audio
handleTranslateAndSpeak()  // Translate + generate audio
handlePlayAudio()     // Manual audio playback
```

---

### Backend (Flask) - `app.py`

#### Routes

**POST /predict** (Existing)
```
Input: {image: base64_string}
Output: {prediction: "A"}
Processing:
  1. Decode base64 image
  2. Extract hand landmarks with MediaPipe
  3. Run through ML model
  4. Return predicted letter
Time: ~100-200ms per frame
```

**GET /get-languages** (New)
```
Input: None
Output: {success: true, languages: {en: "English", es: "Spanish", ...}}
Processing: Return supported languages list
Time: <1ms
```

**POST /translate** (New)
```
Input: {text: "HELLO", target_language: "es"}
Output: {success: true, translated_text: "HOLA"}
Processing:
  1. Validate inputs
  2. Call Google Translate API
  3. Return translated text
Time: ~500ms-2s (API dependency)
```

**POST /translate-and-speak** (New)
```
Input: {text: "HELLO", target_language: "es"}
Output: Binary MP3 audio file
Processing:
  1. Translate text
  2. Generate speech (Google TTS or pyttsx3)
  3. Return audio file
Time: ~1-3s (API dependency)
```

**POST /translate-and-speak-json** (New)
```
Input: {text: "HELLO", target_language: "es"}
Output: {
  success: true,
  translated_text: "HOLA",
  audio_base64: "...",
  language_name: "Spanish"
}
Processing: Same as above, but returns JSON with base64 audio
Time: ~1-3s (API dependency)
```

---

### Translation & TTS Service - `translation_tts_service.py`

#### Core Functions

**`translate_text(text, target_language)`**
```
Input: "HELLO", "es"
Output: (True, "HOLA") or (False, "Error message")
Services:
  • Primary: Google Cloud Translation API
  • Fallback: Return original text
Error Handling:
  • Empty text → False, "No text provided"
  • Invalid language → False, "Language not supported"
  • API error → False, "Translation failed: ..."
```

**`generate_speech_google(text, language_code)`**
```
Input: "HOLA", "es-ES"
Output: (True, "Success", audio_bytes) or (False, "Error", b"")
Services: Google Cloud Text-to-Speech API
Error Handling:
  • Missing TTS client → False, "Service not available"
  • Empty text → False, "No text provided"
  • API error → False, "Google TTS failed: ..."
```

**`generate_speech_pyttsx3(text, language_code, output_path)`**
```
Input: "HOLA", "es-ES", "audio_output_es.mp3"
Output: (True, "Success") or (False, "Error")
Services: pyttsx3 (offline engine)
Output: Saves MP3 file locally
Error Handling:
  • Empty text → False
  • File write error → False
  • Engine error → False
```

**`translate_and_synthesize(text, target_language, use_google_tts)`**
```
Input: "HELLO", "es", True
Output: (True, {
  translated_text: "HOLA",
  audio_bytes: b"...",
  language_name: "Spanish",
  success: True,
  message: "Speech generated successfully"
})
Processing:
  1. Translate
  2. Choose TTS (Google or pyttsx3)
  3. Generate speech
  4. Return combined result
Error Handling: Comprehensive logging + fallback mechanisms
```

---

## Error Handling Strategy

### Frontend Error Handling
```javascript
try {
  const response = await fetch(API_ENDPOINT, {...})
  const data = await response.json()
  
  if (data.success) {
    // Process success
  } else {
    setErrorMessage(data.error)  // Display error
  }
} catch (error) {
  setErrorMessage("Error connecting to service")
  console.error(error)  // Log for debugging
}
```

### Backend Error Handling
```python
try:
  # Process request
  result = translate_text(text, language)
  if result[0]:  # Success
    return jsonify({"success": True, ...})
  else:  # Translation failed
    return jsonify({"success": False, "error": result[1]})
except Exception as e:
  logger.error(f"Error: {str(e)}")
  return jsonify({"success": False, "error": str(e)})
```

### Fallback Mechanisms
```
Google Translate unavailable?
  → Use original text (with warning)

Google TTS unavailable?
  → Fall back to pyttsx3
  → If pyttsx3 also fails → Return error

Invalid language code?
  → Return error response

Empty text input?
  → Return validation error
```

---

## Communication Protocol

### Request/Response Format

**Success Response:**
```json
{
  "success": true,
  "translated_text": "string",
  "audio_base64": "string (optional)",
  "audio_format": "mp3",
  "language": "es",
  "language_name": "Spanish",
  "message": "Status message"
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Descriptive error message"
}
```

### HTTP Status Codes
- `200 OK`: Request processed (check "success" field)
- `400 Bad Request`: Missing required fields
- `500 Internal Server Error`: Server error

---

## Performance Characteristics

### Detection Pipeline (Sign → Letter)
- Webcam capture: 500ms
- Frame encoding: ~50ms
- Network latency: ~10-50ms
- Backend processing: ~100-200ms
- Total: ~660-800ms per prediction

### Translation Pipeline
- API call: ~500ms-2s (Google Translate)
- Response parsing: ~10ms
- Total: ~500-2000ms

### TTS Pipeline
- Google TTS API: ~1-3s
- Network transfer: ~100-500ms
- Audio decode (frontend): ~50ms
- Total: ~1.5-3.5s

### Full Pipeline (Sign → Speech)
- Detection: ~800ms
- Translation: ~1.5s
- TTS: ~2s
- **Total: ~4-5 seconds** (end-to-end)

---

## Configuration & Customization

### Language Addition
Edit `translation_tts_service.py`:
```python
LANGUAGES = {
    'code': {'name': 'Language', 'code': 'code', 'tts_lang': 'en-US'},
    # Add new language here
    'new': {'name': 'New Lang', 'code': 'new', 'tts_lang': 'new-XX'},
}
```

### TTS Speed/Quality
Edit `translation_tts_service.py`:
```python
# Adjust pyttsx3 settings
tts_engine.setProperty('rate', 150)      # Speed (0-300)
tts_engine.setProperty('volume', 0.9)    # Volume (0-1)

# Google TTS supports different voice genders/types
voice = texttospeech.VoiceSelectionParams(
    language_code=language_code,
    ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL,  # or MALE/FEMALE
)
```

### API Timeout Settings
Edit `app.py`:
```python
@app.route("/translate-and-speak-json", methods=["POST"])
def translate_and_speak_json():
    # Add timeout parameter if needed
    timeout = 30  # seconds
```

---

## Security Considerations

1. **API Key Protection**
   - Store `GOOGLE_APPLICATION_CREDENTIALS` in environment variable
   - Never commit key files to Git
   - Use `.gitignore` to exclude credentials

2. **Input Validation**
   - Check text length (max 1000 chars recommended)
   - Validate language codes
   - Sanitize user input

3. **Rate Limiting** (Future Enhancement)
   - Implement request limits per user
   - Add cooldown between API calls
   - Monitor API usage costs

4. **CORS Security**
   - Frontend CORS already configured in app.py
   - Restrict to specific domains in production

---

## Monitoring & Logging

### Backend Logging
```python
import logging
logger = logging.getLogger(__name__)

logger.info(f"Translated to {language}: {text} -> {result}")
logger.warning(f"Service unavailable: {error}")
logger.error(f"Translation error: {str(e)}")
```

### Frontend Logging
```javascript
console.log("Processing...")
console.error("Error:", error)
console.warn("Auto-play prevented by browser")
```

---

## Summary

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Frontend | React | UI, webcam capture, audio playback |
| Backend | Flask | API server, orchestration |
| Detection | MediaPipe + scikit-learn | Hand landmark extraction & classification |
| Translation | Google Cloud Translation API | Multilingual translation |
| TTS | Google Cloud TTS + pyttsx3 | Speech synthesis |
| Storage | Local files | Audio output caching (pyttsx3 mode) |

**Total Integration Points: 5**
- Frontend → Backend prediction
- Frontend → Backend translation
- Frontend → Backend TTS
- Backend → Google Translate API
- Backend → Google TTS API (+ fallback to pyttsx3)
