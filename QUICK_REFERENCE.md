# 🎯 Quick Reference Card - Copy & Keep!

## 📦 Installation (One-Time Setup)

```bash
# 1. Activate environment
cd a:\signlanguage\sign_language_backend
sl_env\Scripts\activate

# 2. Install dependencies
pip install google-cloud-translate==3.11.1 google-cloud-texttospeech==2.14.1 pyttsx3==2.90 flask-cors==4.0.0

# 3. (Optional) Set Google Cloud credentials
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\service-account-key.json"
```

---

## 🚀 Running the System

```bash
# Terminal 1: Backend
cd a:\signlanguage\sign_language_backend
sl_env\Scripts\activate
python app.py

# Terminal 2: Frontend
cd a:\signlanguage\frontend
npm run dev
```

**✓ Ready when you see:**
- Backend: "Running on http://127.0.0.1:5000"
- Frontend: "Local: http://localhost:5173" (or similar)

---

## 📁 Modified & New Files

| File | Type | Location |
|------|------|----------|
| app.py | Modified | sign_language_backend/ |
| CommunicationPage.jsx | Modified | frontend/src/ |
| translation_tts_service.py | **NEW** | sign_language_backend/ |
| SETUP_GUIDE.md | **NEW** | Root |
| ARCHITECTURE.md | **NEW** | Root |
| QUICKSTART.md | **NEW** | Root |
| CODE_EXAMPLES.md | **NEW** | Root |
| WHERE_TO_FIND_WHAT.md | **NEW** | Root |

---

## 🔌 API Endpoints

| Route | Method | Purpose | Input |
|-------|--------|---------|-------|
| `/predict` | POST | Sign detection (unchanged) | image (base64) |
| `/get-languages` | GET | Get supported languages | - |
| `/translate` | POST | Translate only | text, language |
| `/translate-and-speak` | POST | Translate + audio file | text, language |
| `/translate-and-speak-json` | POST | Translate + JSON audio | text, language |

---

## 🌍 Supported Languages

| Code | Language | Code | Language |
|------|----------|------|----------|
| en | English | hi | Hindi |
| es | Spanish | te | Telugu |
| fr | French | ja | Japanese |
| de | German | zh-CN | Chinese |
| pt | Portuguese | ru | Russian |

---

## 🐛 Top 10 Fixes

| Problem | Solution |
|---------|----------|
| "No module named google.cloud" | `pip install google-cloud-translate google-cloud-texttospeech` |
| API credentials error | Set `GOOGLE_APPLICATION_CREDENTIALS` environment variable |
| No audio output | Check Windows audio; reinstall `pyttsx3==2.90` |
| Frontend can't reach backend | Ensure Flask running on 127.0.0.1:5000 |
| Slow translation | Normal (API dependent); check internet speed |
| Error messages in Chinese/other languages | Check language code is valid for Google APIs |
| Browser blocks auto-play audio | User can click "Play Audio" button manually |
| Translation returns same text | Check if Google Translate API enabled in Cloud Console |
| Model predictions wrong | Not related to new features; check training data |
| Translation cost too high | Use pyttsx3 instead of Google TTS (free) |

---

## 📊 Data Flow Summary

```
Sign → Hand Detection → Letter
    ↓
Letters → Sentence (accumulate)
    ↓
Sentence + Language → Google Translate API
    ↓
Translated Text → Google TTS API
    ↓
Audio (MP3) + Text → Frontend
    ↓
User sees text + hears speech
```

---

## 🔑 Configuration Locations

| What | File | Parameter |
|------|------|-----------|
| Supported languages | translation_tts_service.py | LANGUAGES dict |
| TTS speed | translation_tts_service.py | `tts_engine.setProperty('rate', 150)` |
| Default language | CommunicationPage.jsx | `useState("es")` |
| Backend URL | CommunicationPage.jsx | `fetch("http://127.0.0.1:5000/...")` |
| Sign stability | CommunicationPage.jsx | `if (stableCount > 6)` |

---

## 💡 Key Functions

### Backend (Python)
```python
# Main function - does everything
translate_and_synthesize(text, target_language, use_google_tts=True)
# Returns: (success, {translated_text, audio_bytes, language_name})

# Translation only
translate_text(text, target_language)
# Returns: (success, translated_text)

# Google TTS only
generate_speech_google(text, language_code)
# Returns: (success, message, audio_bytes)

# Offline TTS only
generate_speech_pyttsx3(text, language_code, output_path)
# Returns: (success, message)
```

### Frontend (JavaScript)
```javascript
// Translate without audio
handleTranslateOnly()

// Translate + generate audio (recommended)
handleTranslateAndSpeak()

// Play audio manually
handlePlayAudio()
```

---

## ⚡ Performance Targets

| Step | Time | Notes |
|------|------|-------|
| Sign detection | ~700ms | Fixed |
| Translation API | ~500-2s | Network dependent |
| TTS generation | ~1-3s | API dependent |
| **Total pipeline** | **~2-5s** | Acceptable for real-time |

---

## 🛡️ Security Checklist

- [ ] `GOOGLE_APPLICATION_CREDENTIALS` in environment (not in code)
- [ ] Don't share API keys
- [ ] Add key.json to .gitignore
- [ ] Use IAM roles (least privilege)
- [ ] Monitor API usage in Google Cloud Console
- [ ] Set up budget alerts

---

## 🧪 Quick Tests

### Test 1: Check Python imports
```python
from translation_tts_service import translate_and_synthesize
print("✓ OK")
```

### Test 2: Test translation
```python
success, result = translate_and_synthesize("HELLO", "es", False)
print(result['translated_text'])  # Should show "HOLA"
```

### Test 3: Test API endpoint
```powershell
curl "http://127.0.0.1:5000/get-languages"
```

### Test 4: Full frontend test
1. Start both servers
2. Click Start Camera
3. Sign a letter
4. Click "Translate & Speak"
5. See text + hear audio

---

## 📞 Emergency Help

| Error | Fix |
|-------|-----|
| Backend won't start | Check Python syntax: `python app.py` |
| 404 error | Check Flask is actually running |
| 500 error | Check backend console for error message |
| cors error | Frontend URL must be served from http/https (not file://) |
| Audio errors | Check browser console (F12) for specific error |

---

## 🎨 Frontend Customization

```javascript
// Change default language
const [selectedLanguage, setSelectedLanguage] = useState("fr");  // French default

// Change button labels
<button>Custom Label</button>

// Change placeholder text
<p>{sentence || "Custom placeholder"}</p>

// Add new UI elements
<input type="text" value={sentence} onChange={...} />
```

---

## 🔧 Backend Customization

```python
# Add new language
'ko': {'name': 'Korean', 'code': 'ko', 'tts_lang': 'ko-KR'},

# Change TTS speed (pyttsx3)
tts_engine.setProperty('rate', 120)  # Slower

# Change TTS volume
tts_engine.setProperty('volume', 0.8)  # Quieter

# Add validation
if len(text) > 500:
    return False, "Text too long"
```

---

## 📚 Documentation Files

| File | Purpose | Read If... |
|------|---------|-----------|
| SETUP_GUIDE.md | Installation + API setup | First time setup |
| ARCHITECTURE.md | System design | Need to understand design |
| QUICKSTART.md | Quick ref + troubleshooting | Need help |
| CODE_EXAMPLES.md | Customization examples | Want to extend system |
| WHERE_TO_FIND_WHAT.md | Navigation guide | Lost in codebase |

---

## ✅ Health Check

Run this weekly:

```bash
# 1. Check dependencies
pip list | grep -E "google|pyttsx3|flask"

# 2. Test backend API
curl http://127.0.0.1:5000/get-languages

# 3. Check disk space (for audio files if using pyttsx3)
dir | measure-object -property length -sum

# 4. Monitor Google Cloud usage
# Visit: https://console.cloud.google.com/billing

# 5. Check system logs
Get-EventLog -LogName Application -Newest 5
```

---

## 🚀 Next Steps

1. **Immediate:** Install dependencies, run system
2. **Short-term:** Test all languages, explore UI
3. **Medium-term:** Read ARCHITECTURE.md, understand data flow
4. **Long-term:** Customize with CODE_EXAMPLES.md ideas

---

## 📋 Feature Checklist

- [x] Real-time sign detection
- [x] English text output
- [x] Multilingual translation (10 languages)
- [x] Automatic speech generation
- [x] User language selection
- [x] Error handling
- [x] Accessibility features
- [ ] Offline mode (future)
- [ ] Custom vocabularies (future)
- [ ] User accounts (future)

---

## 💾 Backup Important Files

```bash
# Before making changes:
copy app.py app.py.backup
copy CommunicationPage.jsx CommunicationPage.jsx.backup
copy translation_tts_service.py translation_tts_service.py.backup
```

---

## 🎓 Learning Path

**Beginner:** Read QUICKSTART.md + SETUP_GUIDE.md
**Intermediate:** Read ARCHITECTURE.md + understand data flow
**Advanced:** Read CODE_EXAMPLES.md + modify code

---

**Saved: Keep this reference nearby for quick access!**
**Questions? Check the documentation files in the root directory.**
