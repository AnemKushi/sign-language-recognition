# 🚀 Quick Start & Troubleshooting

## ⚡ Quick Start (5 Minutes)

### 1️⃣ Install Dependencies
```bash
cd a:\signlanguage\sign_language_backend
sl_env\Scripts\activate
pip install google-cloud-translate==3.11.1 google-cloud-texttospeech==2.14.1 pyttsx3==2.90 flask-cors==4.0.0
```

### 2️⃣ (Optional) Set Google Cloud Credentials
```powershell
# Get your service account JSON file first (see SETUP_GUIDE.md)
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\key.json"
```

### 3️⃣ Start Backend
```bash
cd a:\signlanguage\sign_language_backend
sl_env\Scripts\activate
python app.py
```

### 4️⃣ Start Frontend (New Terminal)
```bash
cd a:\signlanguage\frontend
npm run dev
```

### 5️⃣ Test It
- Open frontend URL
- Click "Start Camera"
- Sign a letter
- Select language
- Click "Translate & Speak"
- ✓ Done!

---

## 🔧 Configuration Quick Reference

### Supported Languages
Add/modify in `translation_tts_service.py`, `LANGUAGES` dict:

```python
LANGUAGES = {
    'en': {'name': 'English', 'code': 'en', 'tts_lang': 'en-US'},
    'es': {'name': 'Spanish', 'code': 'es', 'tts_lang': 'es-ES'},
    'fr': {'name': 'French', 'code': 'fr', 'tts_lang': 'fr-FR'},
    'de': {'name': 'German', 'code': 'de', 'tts_lang': 'de-DE'},
    'hi': {'name': 'Hindi', 'code': 'hi', 'tts_lang': 'hi-IN'},
    'te': {'name': 'Telugu', 'code': 'te', 'tts_lang': 'te-IN'},
    'ja': {'name': 'Japanese', 'code': 'ja', 'tts_lang': 'ja-JP'},
    'zh-CN': {'name': 'Chinese', 'code': 'zh-CN', 'tts_lang': 'zh-CN'},
    'pt': {'name': 'Portuguese', 'code': 'pt', 'tts_lang': 'pt-BR'},
    'ru': {'name': 'Russian', 'code': 'ru', 'tts_lang': 'ru-RU'},
}
```

### Adjust TTS Speed (pyttsx3)
Edit `translation_tts_service.py`:
```python
tts_engine.setProperty('rate', 150)  # 0-300 (default 200)
```

### Default Language Dropdown
Edit `CommunicationPage.jsx`:
```javascript
const [selectedLanguage, setSelectedLanguage] = useState("es");  // Change default here
```

### Max Text Length
Edit `translation_tts_service.py` (add validation):
```python
def translate_text(text, target_language):
    if len(text) > 1000:
        return False, "Text too long (max 1000 chars)"
```

---

## 🐛 Common Issues & Fixes

### ❌ "No module named 'google.cloud'"
```bash
pip install google-cloud-translate google-cloud-texttospeech
```

### ❌ "GOOGLE_APPLICATION_CREDENTIALS environment variable is not set"
**Option 1:** Set environment variable (see setup guide)
**Option 2:** Let it fall back to pyttsx3 (will work, just slower)

### ❌ "No audio output"
```bash
# Check if pyttsx3 is installed
pip install pyttsx3==2.90

# Check Windows audio settings:
# Right-click speaker icon → Sound settings → Check volume
```

### ❌ "Translation returns original text"
- Google API might be unavailable
- Check logs for error messages
- Verify API credentials are valid
- Check internet connection

### ❌ "Frontend can't connect to backend"
```bash
# Make sure Flask is running on 127.0.0.1:5000
# Check if port 5000 is not blocked by firewall

# Test manually:
# In PowerShell:
curl http://127.0.0.1:5000/get-languages
```

### ❌ "Audio not auto-playing in browser"
This is normal (browser security). User can:
- Click "Play Audio" button manually
- Check browser permissions (Settings → Privacy)

### ❌ "Slow translation speed"
- Normal with API (~1-2 seconds)
- Check internet speed
- Consider caching translations client-side

### ❌ "Model predictions wrong"
- This is a detection issue, not translation
- Check sign language dataset quality
- May need to retrain model
- Not related to new translation features

---

## 📝 Code Changes Summary

### Files Modified
1. **`app.py`** - Added 4 new routes + import
2. **`CommunicationPage.jsx`** - Updated UI + added new functions

### Files Created
1. **`translation_tts_service.py`** - Translation & TTS logic
2. **`SETUP_GUIDE.md`** - Installation guide
3. **`ARCHITECTURE.md`** - System design
4. **`QUICKSTART.md`** - This file

### No Breaking Changes
- All existing code still works
- Backward compatible with old version
- Can disable features by not using buttons

---

## 🧪 Testing Checklist

- [ ] Dependencies installed (`pip list`)
- [ ] Google credentials set (if using API)
- [ ] Backend starts without errors
- [ ] Frontend connects to backend
- [ ] Camera works
- [ ] Sign detection works (letter appears)
- [ ] Sentence accumulation works
- [ ] Language dropdown populated
- [ ] "Translate Text" button works
- [ ] "Translate & Speak" button works
- [ ] Audio plays
- [ ] Try different languages
- [ ] Clear button works
- [ ] Error messages display correctly

---

## 📊 Testing with cURL (Backend Only)

### Get Languages
```powershell
curl "http://127.0.0.1:5000/get-languages"
```

### Translate Only
```powershell
$json = @{
    text = "HELLO WORLD"
    target_language = "es"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://127.0.0.1:5000/translate" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $json
```

### Translate + Speak (JSON Response)
```powershell
$json = @{
    text = "HELLO"
    target_language = "fr"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://127.0.0.1:5000/translate-and-speak-json" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $json
```

---

## 📚 API Endpoints Reference

| Endpoint | Method | Input | Output |
|----------|--------|-------|--------|
| `/predict` | POST | image (base64) | predicted letter |
| `/get-languages` | GET | - | list of languages |
| `/translate` | POST | text, language | translated text |
| `/translate-and-speak` | POST | text, language | audio file (MP3) |
| `/translate-and-speak-json` | POST | text, language | JSON with audio_base64 |

---

## 🎯 Development Tips

### Add New Language
1. Add to `LANGUAGES` dict in `translation_tts_service.py`
2. Make sure language code is valid for Google Translate
3. Make sure TTS language code is valid for Google TTS
4. Frontend will auto-populate from backend

### Debug Translation
```python
# In Python terminal
from translation_tts_service import translate_text
success, text = translate_text("HELLO", "es")
print(f"Success: {success}, Result: {text}")
```

### Debug Audio Generation
```python
from translation_tts_service import generate_speech_google
success, msg, audio_bytes = generate_speech_google("HOLA", "es-ES")
print(f"Success: {success}, Size: {len(audio_bytes)} bytes")
```

### Debug Frontend API Calls
```javascript
// In browser console (F12)
fetch("http://127.0.0.1:5000/get-languages")
  .then(r => r.json())
  .then(d => console.log(d))
```

---

## 🚀 Next Steps / Enhancements

1. **Add Caching**
   - Cache translated text
   - Reduce API calls
   - Faster repeats

2. **Language Detection**
   - Auto-detect input language
   - Translate from any language to any language

3. **History/Favorites**
   - Save favorite translations
   - Quick access to common phrases

4. **Batch Processing**
   - Multiple sentences at once
   - Export to file

5. **Custom Voices**
   - Different voice genders/types
   - Voice selection UI

6. **Accessibility**
   - Keyboard shortcuts
   - Screen reader support
   - High contrast mode

7. **Mobile App**
   - React Native version
   - Offline mode support

---

## 📞 Getting Help

1. **Check logs**: Terminal output for backend errors
2. **Check browser console**: F12 → Console for frontend errors
3. **Verify setup**: Follow SETUP_GUIDE.md step-by-step
4. **Test endpoints**: Use cURL to test backend directly
5. **Check permissions**: Verify firewall isn't blocking port 5000

---

## 💡 Performance Optimization

### Reduce Latency
1. Ensure good internet for API calls
2. Cache API credentials
3. Use `/translate-and-speak-json` instead of `/translate-and-speak` (might be faster)
4. Keep sentences short (< 100 characters)

### Reduce Costs
1. Use pyttsx3 instead of Google TTS (free)
2. Implement translation caching
3. Batch API calls if possible
4. Monitor Google Cloud usage dashboard

### Improve User Experience
1. Show loading spinners during processing
2. Provide error messages clearly (done!)
3. Allow manual audio playback if auto-play blocked
4. Pre-load common languages

---

## 📋 Environment Variables

Required (if using Google Cloud):
```
GOOGLE_APPLICATION_CREDENTIALS=path/to/key.json
```

Optional (Flask):
```
FLASK_ENV=development
FLASK_DEBUG=True
```

---

## 🔒 Security Notes

1. **Never share** your Google Cloud API key
2. **Store** GOOGLE_APPLICATION_CREDENTIALS in environment, not in code
3. **Use .gitignore** to exclude key files:
   ```
   *.json
   .env
   .DS_Store
   ```
4. **In production** use proper secret management (AWS Secrets, Azure Key Vault, etc.)

---

## 📊 Project Structure

```
sign_language_backend/
├── app.py                          (Main Flask app - MODIFIED)
├── translation_tts_service.py      (Translation/TTS - NEW)
├── real_time_predict.py            (Unchanged)
├── train_model.py                  (Unchanged)
└── models/
    └── sign_model_full.pkl         (Unchanged)

frontend/
└── src/
    ├── CommunicationPage.jsx       (Updated - MODIFIED)
    ├── App.jsx                     (Unchanged)
    └── App.css                     (Unchanged)

Documentation/
├── SETUP_GUIDE.md                 (Installation - NEW)
├── ARCHITECTURE.md                (System design - NEW)
└── QUICKSTART.md                  (This file - NEW)
```

---

**Last Updated:** April 2026
**Status:** ✅ Ready for Production
