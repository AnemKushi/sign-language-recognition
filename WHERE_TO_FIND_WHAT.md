# 📍 Where to Find What - Complete Navigation Guide

## 🗂️ File Locations

### Backend Files (Python)
```
A:\signlanguage\sign_language_backend\
│
├── app.py                           ← MODIFIED (added 4 new routes)
│   └── Lines 1-10: Added new imports
│       Lines 48-140: Added 4 new routes
│
├── translation_tts_service.py       ← NEW (main translation/TTS logic)
│   ├── translate_text()             → Handles Google Translate
│   ├── generate_speech_google()     → Google Cloud TTS
│   ├── generate_speech_pyttsx3()    → Offline TTS fallback
│   └── translate_and_synthesize()   → Combined function
│
├── requirements.txt                 ← OPTIONAL (list of new dependencies)
│
└── models/
    └── sign_model_full.pkl          ← UNCHANGED
```

### Frontend Files (React)
```
A:\signlanguage\frontend\
│
└── src/
    ├── CommunicationPage.jsx        ← MODIFIED (added hooks, functions, UI)
    │   ├── Lines 1-35: New state variables
    │   ├── Lines 37-45: useEffect for language fetching
    │   ├── Lines 140-190: New translation functions
    │   └── Lines 210-310: New UI sections
    │
    ├── App.jsx                      ← UNCHANGED
    └── App.css                      ← UNCHANGED (but can add CSS if needed)
```

### Documentation Files
```
A:\signlanguage\
│
├── SETUP_GUIDE.md                  ← Installation & configuration
├── ARCHITECTURE.md                 ← System design & data flow
├── QUICKSTART.md                   ← Quick reference & troubleshooting
├── CODE_EXAMPLES.md                ← Customization examples
└── WHERE_TO_FIND_WHAT.md          ← This file
```

---

## 🔍 Detailed Code Locations

### Backend Changes

#### 1️⃣ **File: `app.py`** (Lines 1-10)
**What:** Import statements for new services

**Original:**
```python
from flask import Flask, request, jsonify
import cv2
import mediapipe as mp
import numpy as np
import joblib
import base64

app = Flask(__name__)
from flask_cors import CORS
CORS(app)
```

**Modified to:**
```python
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
    translate_text
)

app = Flask(__name__)
from flask_cors import CORS
CORS(app)
```

**Why:** Added new imports needed for the translation service

---

#### 2️⃣ **File: `app.py`** (Lines 48-50)
**What:** Added after the existing `/predict` route

**Location:** After the closing `}` of the `/predict` route, before `if __name__`

**Content Added:**
```python
# ============ NEW: TRANSLATION & TTS ROUTES ============

# Route 1: GET /get-languages
# Route 2: POST /translate (translation only)
# Route 3: POST /translate-and-speak (returns MP3 file)
# Route 4: POST /translate-and-speak-json (returns JSON with audio)

# ============ END: NEW ROUTES ============
```

**See:** [Actual code here](app.py) - Lines 48-140

---

#### 3️⃣ **File: `translation_tts_service.py`** (NEW - Complete file)
**What:** All translation and TTS logic

**Main Functions:**
- `translate_text(text, target_language)` → Line ~80
- `generate_speech_google(text, language_code)` → Line ~120
- `generate_speech_pyttsx3(text, language_code, output_path)` → Line ~170
- `translate_and_synthesize(text, target_language, use_google_tts)` → Line ~230
- `get_available_languages()` → Line ~310

**Configuration:**
- Supported languages: Line ~45-60
- pyttsx3 settings: Line ~27-30

---

### Frontend Changes

#### 1️⃣ **File: `CommunicationPage.jsx`** (Lines 1-45)
**What:** New state variables for translation/TTS

**Added:**
```javascript
// Translation and TTS states (NEW)
const [availableLanguages, setAvailableLanguages] = useState({});
const [selectedLanguage, setSelectedLanguage] = useState("es");
const [translatedText, setTranslatedText] = useState("");
const [isTranslating, setIsTranslating] = useState(false);
const [isSpeaking, setIsSpeaking] = useState(false);
const [statusMessage, setStatusMessage] = useState("");
const [audioUrl, setAudioUrl] = useState(null);
const [errorMessage, setErrorMessage] = useState("");
```

---

#### 2️⃣ **File: `CommunicationPage.jsx`** (Lines 37-45)
**What:** Initial effect to fetch available languages

**Added:**
```javascript
useEffect(() => {
  const fetchLanguages = async () => {
    try {
      const response = await fetch("http://127.0.0.1:5000/get-languages");
      // ...
    }
  };
  fetchLanguages();
}, []);
```

---

#### 3️⃣ **File: `CommunicationPage.jsx`** (Lines 140-190)
**What:** New functions for translation and TTS

**Functions Added:**
- `handleTranslateOnly()` → Line 146
- `handleTranslateAndSpeak()` → Line 180
- `handlePlayAudio()` → Line 230

---

#### 4️⃣ **File: `CommunicationPage.jsx`** (Lines 260-340)
**What:** New UI components in JSX

**Added Sections:**
```javascript
{/* Language Selection */}
<div className="translation">
  <label>Select Language: </label>
  <select value={selectedLanguage} onChange={...}>
    {/* Dynamic language options */}
  </select>
</div>

{/* Action Buttons */}
<div className="translation-buttons">
  <button onClick={handleTranslateOnly}>Translate Text</button>
  <button onClick={handleTranslateAndSpeak}>Translate & Speak</button>
</div>

{/* Results Display */}
{translatedText && (
  <div className="translated-box">
    {/* Translated text display */}
  </div>
)}

{/* Audio Player */}
<audio ref={audioRef} controls />

{/* Status/Error Messages */}
{statusMessage && <div>...</div>}
{errorMessage && <div>...</div>}
```

---

## 🔗 Data Flow Path

### Flow 1: Sign Detection (Unchanged)
```
Browser Camera
    ↓
CommunicationPage.jsx captureFrame()
    ↓
POST /predict (app.py)
    ↓
Backend processes with MediaPipe + model
    ↓
Returns: {prediction: "A"}
    ↓
Frontend accumulates letters → sentence
```

### Flow 2: Translation & TTS (NEW)
```
User clicks "Translate & Speak"
    ↓
Frontend: handleTranslateAndSpeak()
    ↓
POST /translate-and-speak-json (app.py:130)
    ↓
Backend calls translate_and_synthesize()
    ↓
translation_tts_service.py:
  1. translate_text() → calls Google Translate API
  2. generate_speech_google() → calls Google TTS API
  3. Returns {translated_text, audio_base64}
    ↓
Frontend:
  1. Displays translated text
  2. Plays audio automatically
```

---

## 🎯 API Endpoints Quick Map

| Route | File | Line | Input | Output |
|-------|------|------|-------|--------|
| `GET /get-languages` | app.py | 51-58 | - | languages JSON |
| `POST /translate` | app.py | 60-85 | text, language | translated text |
| `POST /translate-and-speak` | app.py | 87-125 | text, language | MP3 file |
| `POST /translate-and-speak-json` | app.py | 127-160 | text, language | JSON + audio |

---

## 🏗️ Component Hierarchy

```
CommunicationPage.jsx (Main Component)
├── State (28 useState hooks + 3 useRef)
├── Effects (2 useEffect)
├── Handlers
│   ├── handleStartCam()         (Camera)
│   ├── handleStopCam()          (Camera)
│   ├── captureFrame()           (Detection)
│   ├── handleClear()            (Clear)
│   ├── handleTranslateOnly()    (NEW)
│   ├── handleTranslateAndSpeak() (NEW)
│   └── handlePlayAudio()        (NEW)
└── JSX
    ├── Camera section
    ├── Detection display
    ├── Sentence display
    └── Translation section (NEW)
        ├── Language selector (NEW)
        ├── Action buttons (NEW)
        ├── Translation display (NEW)
        ├── Audio player (NEW)
        └── Messages (NEW)
```

---

## 🔧 Configuration Locations

### Language Configuration
- **File:** `translation_tts_service.py`
- **Section:** `LANGUAGES` dictionary (Lines 45-60)
- **How to modify:** Add new language code + name + TTS code

### TTS Speed/Quality
- **File:** `translation_tts_service.py`
- **Line:** ~30
- **Code:** `tts_engine.setProperty('rate', 150)`

### Default Language
- **File:** `CommunicationPage.jsx`
- **Line:** ~22
- **Code:** `const [selectedLanguage, setSelectedLanguage] = useState("es");`

### API Base URL
- **File:** `CommunicationPage.jsx`
- **Lines:** 46, 75, 162, 180
- **Code:** `fetch("http://127.0.0.1:5000/...");`

### Stability Detection (Sign Detection)
- **File:** `CommunicationPage.jsx`
- **Line:** ~107
- **Code:** `if (stableCount > 6 && newPrediction !== "-")`

---

## 📊 Variable Naming Convention

### Frontend Variables
- `is*` prefix → boolean state (isTranslating, isSpeaking)
- `*Ref` suffix → useRef hooks (audioRef, videoRef)
- `handle*` prefix → event handlers
- `*Message` suffix → UI messages (statusMessage, errorMessage)

### Backend Variables
- `*_path` suffix → file paths
- `*_client` suffix → API client objects
- `*_success` suffix → success flags
- Lowercase with `_` → database/config items

---

## 🔌 External Dependencies

### Backend Imports
```python
# Google Cloud (optional)
from google.cloud import translate_v2
from google.cloud import texttospeech

# Offline fallback
import pyttsx3

# Flask
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
```

### Frontend Dependencies
```javascript
// Already in project
import React, { useRef, useState, useEffect }

// No new npm packages needed!
// Uses built-in browser APIs (Fetch, Blob, URL, Audio)
```

---

## 🚀 Execution Flow (Complete)

```
1. User starts frontend
   → Browser loads CommunicationPage.jsx
   → useEffect runs: fetches available languages
   → GET /get-languages → returns language list

2. User starts camera
   → handleStartCam() activates webcam
   → useEffect interval starts (500ms)

3. Every 500ms
   → captureFrame() sends frame to backend
   → POST /predict → returns letter prediction
   → Stability logic checks if consistent
   → If stable: add to sentence

4. User clicks "Translate & Speak"
   → handleTranslateAndSpeak() runs
   → POST /translate-and-speak-json
   → Backend: translate_and_synthesize(text, language)
     a) Call Google Translate API
     b) Call Google TTS API (or fallback to pyttsx3)
     c) Return JSON with audio_base64
   → Frontend receives response
   → Frontend: decode base64 → create Blob → set audio source
   → Audio auto-plays (or user clicks button)

5. User clicks Clear
   → handleClear() resets all state
   → Sentence cleared, translation cleared, audio cleared
```

---

## 🐛 Debugging: Where to Look

**Frontend not updating language list?**
- Check: CommunicationPage.jsx useEffect (line 37-45)
- Check: Browser console for fetch errors

**Translation returning English?**
- Check: translation_tts_service.py line 90 (language validation)
- Check: Backend logs for API errors

**No audio output?**
- Check: translation_tts_service.py line 168 (pyttsx3 fallback)
- Check: Windows audio settings
- Check: Browser permissions for autoplay

**Backend not starting?**
- Check: app.py imports (lines 1-15)
- Check: translation_tts_service.py exists
- Check: Google credentials set (if using API)

**Slow performance?**
- Check: Network latency to Google APIs
- Check: Model prediction speed (app.py lines 36-45)
- Check: Browser console for UI delays

---

## 📈 Performance Metrics

| Operation | Time | Location |
|-----------|------|----------|
| Sign detection | 100-200ms | app.py /predict |
| API call overhead | 200-500ms | network |
| Translation | 500-2s | Google Translate API |
| TTS generation | 1-3s | Google TTS API |
| Audio playback | instant | browser |

---

## ✅ Verification Checklist

- [ ] Can find app.py (/backend/)
- [ ] Can find CommunicationPage.jsx (/frontend/src/)
- [ ] Can find translation_tts_service.py (/backend/)
- [ ] Can locate new routes in app.py (lines 48-160)
- [ ] Can locate new state in CommunicationPage.jsx (lines 1-45)
- [ ] Can locate new UI in CommunicationPage.jsx (lines 260-340)
- [ ] Understand Flow 1 (sign detection)
- [ ] Understand Flow 2 (translation & TTS)
- [ ] Can identify all 4 API endpoints
- [ ] Know where to add custom languages
- [ ] Know where to adjust settings

---

**Ready to explore the code? Start with the file locations above, then dive into specific sections!**
