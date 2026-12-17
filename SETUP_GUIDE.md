# 🚀 Sign Language Translation & TTS Extension Setup Guide

## 📋 Overview
This guide shows how to set up multilingual translation and text-to-speech for your sign language detection system.

---

## 🔧 Phase 1: Install Required Libraries

### Backend Dependencies (Python)
Run these commands in your `sign_language_backend` folder:

```bash
# Activate your virtual environment
sl_env\Scripts\activate

# Install required packages
pip install google-cloud-translate==3.11.1
pip install google-cloud-texttospeech==2.14.1
pip install pyttsx3==2.90
pip install flask-cors==4.0.0
```

### Check Installation
```bash
# Verify all imports work
python -c "from translation_tts_service import translate_and_synthesize; print('✓ All imports OK')"
```

---

## 🔑 Phase 2: Google Cloud Setup (IMPORTANT!)

### Option A: Using Google Cloud API (Recommended)
#### Step 1: Create Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (name it "SignLanguageTTS")
3. Enable these APIs:
   - Cloud Translation API
   - Cloud Text-to-Speech API

#### Step 2: Create Service Account
1. Go to "Service Accounts" (search in console)
2. Click "Create Service Account"
3. Fill in details (name: "sign-language-app")
4. Click "Create and Continue"
5. Grant roles: "Editor" (or more restrictively: "Cloud Translation User" + "Cloud Text-to-Speech User")
6. Click "Continue" then "Done"

#### Step 3: Create and Download JSON Key
1. Find your service account in the list
2. Click on it
3. Go to "Keys" tab
4. Click "Add Key" → "Create new key"
5. Choose "JSON" and click "Create"
6. A JSON file downloads automatically

#### Step 4: Set Environment Variable
**On Windows (PowerShell):**
```powershell
# Replace PATH with actual path to your JSON file
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\your-service-account-key.json"
```

**On Windows (Command Prompt):**
```cmd
set GOOGLE_APPLICATION_CREDENTIALS=C:\path\to\your-service-account-key.json
```

**Make it Permanent (Windows):**
1. Right-click "This PC" or "My Computer"
2. Click "Properties"
3. Click "Advanced system settings"
4. Click "Environment Variables"
5. Under "User variables" click "New"
6. Variable name: `GOOGLE_APPLICATION_CREDENTIALS`
7. Variable value: `C:\path\to\your-service-account-key.json`
8. Click OK and restart VS Code / Terminal

### Option B: Fallback (No API Key)
If you don't set up Google Cloud, the system falls back to **pyttsx3** (offline TTS).
- Works without internet
- Limited language support
- Generated locally
- No API costs

---

## 🗂️ Phase 3: File Structure After Changes

```
sign_language_backend/
├── app.py                           ✅ MODIFIED (new routes added)
├── translation_tts_service.py       ✅ NEW (translation & TTS logic)
├── real_time_predict.py             (unchanged)
├── train_model.py                   (unchanged)
└── models/
    └── sign_model_full.pkl          (unchanged)

frontend/
└── src/
    ├── CommunicationPage.jsx        ✅ MODIFIED (new UI + API calls)
    ├── App.jsx                      (unchanged)
    └── App.css                      (unchanged)
```

---

## ▶️ Phase 4: Running the System

### Terminal 1: Start Backend
```bash
cd a:\signlanguage\sign_language_backend
sl_env\Scripts\activate

# Set Google Cloud credentials (if using Google API)
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\key.json"

# Run Flask server
python app.py
```
✓ You should see: `Running on http://127.0.0.1:5000`

### Terminal 2: Start Frontend
```bash
cd a:\signlanguage\frontend
npm run dev
```
✓ Navigate to the local URL shown (usually `http://localhost:5173`)

---

## 📊 Data Flow Diagram

```
User signs → Webcam → Backend (/predict route)
    ↓
Letter Predicted
    ↓
Letters → Sentence (frontend accumulates)
    ↓
User clicks "Translate & Speak"
    ↓
Frontend sends to Backend (/translate-and-speak-json)
    ↓
Backend: Translate (Google Translate API)
    ↓
Backend: Generate Speech (Google TTS or pyttsx3)
    ↓
Backend returns: {translated_text, audio_base64}
    ↓
Frontend: Display translated text + Auto-play audio
```

---

## ✅ Testing the Setup

### Test 1: Check Backend Services
```bash
# In Python terminal (with environment activated)
from translation_tts_service import translate_and_synthesize, get_available_languages

# Get available languages
languages = get_available_languages()
print(languages)

# Test translation
success, result = translate_and_synthesize("Hello world", "es", use_google_tts=False)
print(result)
```

### Test 2: Test via Frontend
1. Open the frontend app
2. Click "Start Camera"
3. Form a short word (e.g., "HI" or "YES")
4. Select a language
5. Click "Translate & Speak"
6. Should see translated text and hear audio

### Test 3: Test via cURL (Backend only)
```bash
# In PowerShell
$body = @{
    text = "HELLO"
    target_language = "es"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://127.0.0.1:5000/translate-and-speak-json" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $body
```

---

## 🐛 Troubleshooting

### Error: "No module named 'google.cloud'"
**Solution:** 
```bash
pip install google-cloud-translate google-cloud-texttospeech
```

### Error: "GOOGLE_APPLICATION_CREDENTIALS not set"
**Solution:** 
- You're using Google API but haven't set credentials
- Either set the environment variable (see Phase 2)
- Or let it fall back to pyttsx3

### Error: "Translation service unavailable"
**Solution:**
- Check internet connection
- Verify Google Cloud credentials are valid
- Check that APIs are enabled in Google Cloud Console
- Check your Google Cloud project has billing enabled

### Error: "Audio not playing"
**Solution:**
- Check browser console for errors (F12)
- Verify pyttsx3 is installed (if fallback mode)
- Try using "/translate-and-speak" route for direct audio file download

### No audio output from pyttsx3
**Solution:**
- Check Windows audio settings
- Try: `pip install pyttsx3==2.90` (specific version)
- Restart Python script after reinstalling

---

## 📝 API Reference

### Endpoint 1: Get Available Languages
```
GET /get-languages
Response: {"success": true, "languages": {"en": "English", "es": "Spanish", ...}}
```

### Endpoint 2: Translate Only
```
POST /translate
Body: {"text": "HELLO", "target_language": "es"}
Response: {"success": true, "translated_text": "HOLA", ...}
```

### Endpoint 3: Translate + Speak (Returns Audio File)
```
POST /translate-and-speak
Body: {"text": "HELLO", "target_language": "es"}
Response: Binary MP3 audio file
```

### Endpoint 4: Translate + Speak (Returns JSON with Audio)
```
POST /translate-and-speak-json
Body: {"text": "HELLO", "target_language": "es"}
Response: {
    "success": true,
    "translated_text": "HOLA",
    "audio_base64": "...",
    "language_name": "Spanish"
}
```

---

## 🎯 Supported Languages

| Code | Language | TTS Support |
|------|----------|------------|
| en | English | ✓ |
| es | Spanish | ✓ |
| fr | French | ✓ |
| de | German | ✓ |
| hi | Hindi | ✓ |
| te | Telugu | ✓ |
| ja | Japanese | ✓ |
| zh-CN | Chinese | ✓ |
| pt | Portuguese | ✓ |
| ru | Russian | ✓ |

---

## 💡 Pro Tips

1. **First Time Setup**: Start with pyttsx3 (no API needed), then set up Google Cloud for better quality
2. **Error Handling**: All endpoints return `{"success": false, "error": "..."}` on failure
3. **Auto-play Audio**: Browser may block auto-play. User can click "Play Audio" button
4. **Language Detection**: You can also detect input language and translate accordingly
5. **Batch Processing**: For multiple sentences, call API multiple times

---

## 📚 Additional Resources

- [Google Cloud Translation Docs](https://cloud.google.com/translate/docs)
- [Google Cloud TTS Docs](https://cloud.google.com/text-to-speech/docs)
- [pyttsx3 Docs](https://pypi.org/project/pyttsx3/)
- [Flask Documentation](https://flask.palletsprojects.com/)

---

## ❓ Still Need Help?

Check the logs in:
- **Backend**: Terminal output (debug=True in Flask)
- **Frontend**: Browser console (F12 → Console tab)
- **System**: Environment variables confirmation
