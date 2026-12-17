# 💻 Code Examples & Customization Guide

## Example 1: Using Translation Service Standalone

```python
# In your own script or module
from translation_tts_service import translate_and_synthesize, get_available_languages

# Get supported languages
languages = get_available_languages()
print(languages)
# Output: {'en': 'English', 'es': 'Spanish', 'fr': 'French', ...}

# Translate and synthesize speech
text = "HELLO WORLD"
target_language = "es"

success, result = translate_and_synthesize(text, target_language, use_google_tts=True)

if success:
    print(f"Translated: {result['translated_text']}")
    print(f"Audio size: {len(result.get('audio_bytes', b''))} bytes")
    print(f"Message: {result['message']}")
else:
    print(f"Error: {result['message']}")
```

---

## Example 2: Translation Only (No Audio)

```python
from translation_tts_service import translate_text

# Simple translation
text = "HELLO"
language = "fr"

success, translated = translate_text(text, language)

if success:
    print(f"Original: {text}")
    print(f"Translated: {translated}")
else:
    print(f"Error: {translated}")
```

---

## Example 3: Custom Frontend Function - Save Translation to File

```javascript
// Add this to CommunicationPage.jsx

const handleSaveTranslation = async () => {
  if (!translatedText) {
    setErrorMessage("No translation to save");
    return;
  }

  const content = `Original: ${sentence}\nTranslated: ${translatedText}\nLanguage: ${availableLanguages[selectedLanguage]}`;
  const blob = new Blob([content], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `translation_${selectedLanguage}_${Date.now()}.txt`;
  link.click();
  URL.revokeObjectURL(url);
};

// Add button to UI
<button onClick={handleSaveTranslation}>
  💾 Save Translation
</button>
```

---

## Example 4: Add Translation History

```javascript
// Extend CommunicationPage.jsx state
const [translationHistory, setTranslationHistory] = useState([]);

// Modify handleTranslateAndSpeak to save history
const handleTranslateAndSpeak = async () => {
  // ... existing code ...
  
  if (data.success) {
    setTranslatedText(data.translated_text);
    
    // NEW: Save to history
    const historyItem = {
      id: Date.now(),
      original: sentence,
      translated: data.translated_text,
      language: selectedLanguage,
      timestamp: new Date().toLocaleString()
    };
    setTranslationHistory([historyItem, ...translationHistory.slice(0, 9)]); // Keep last 10
    
    // ... rest of code ...
  }
};

// Add history display component
<div className="history-section">
  <h3>Recent Translations</h3>
  {translationHistory.map(item => (
    <div key={item.id} className="history-item">
      <p><strong>{item.original}</strong> → {item.translated}</p>
      <small>{item.language} | {item.timestamp}</small>
    </div>
  ))}
</div>
```

---

## Example 5: Add Detection Confidence to Backend

```python
# Modify app.py predict route to return confidence

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json["image"]
        encoded_data = data.split(",")[1]
        nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
        frame = cv2.imdecode(nparr, cv2.COLOR_BGR2RGB)

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)

        prediction = "-"
        confidence = 0.0

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            landmarks = []
            for lm in hand_landmarks.landmark:
                landmarks.extend([lm.x, lm.y, lm.z])

            landmarks = np.array(landmarks).reshape(1, -1)
            prediction = clf.predict(landmarks)[0]
            
            # NEW: Get confidence
            if hasattr(clf, 'predict_proba'):
                confidence = np.max(clf.predict_proba(landmarks))
            else:
                confidence = 0.95  # Default for some models

        return jsonify({
            "prediction": prediction,
            "confidence": float(confidence)  # NEW
        })

    except Exception as e:
        return jsonify({"error": str(e)})
```

---

## Example 6: Add Sentence Autocorrect

```python
# In translation_tts_service.py, add this function

def autocorrect_sentence(sentence, language="en"):
    """
    Basic autocorrect for common mistakes
    """
    corrections = {
        "HELO": "HELLO",
        "WRLD": "WORLD",
        "THK": "THANK",
        "PLEASSE": "PLEASE",
    }
    
    result = sentence.upper()
    for mistake, correct in corrections.items():
        result = result.replace(mistake, correct)
    
    return result

# Use in backend
from translation_tts_service import autocorrect_sentence

@app.route("/autocorrect", methods=["POST"])
def autocorrect():
    try:
        data = request.json
        text = data.get("text", "")
        corrected = autocorrect_sentence(text)
        return jsonify({"success": True, "original": text, "corrected": corrected})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})
```

---

## Example 7: Custom Language Addition

```python
# In translation_tts_service.py, add to LANGUAGES dict

LANGUAGES = {
    # ... existing languages ...
    
    # NEW: Add Arabic
    'ar': {
        'name': 'Arabic',
        'code': 'ar',
        'tts_lang': 'ar-SA'
    },
    
    # NEW: Add Thai
    'th': {
        'name': 'Thai',
        'code': 'th',
        'tts_lang': 'th-TH'
    },
}
```

**Note:** Verify these language codes are supported by Google Translate and Google TTS APIs.

---

## Example 8: Batch Translation (Multiple Sentences)

```python
# Backend route for batch translation
from translation_tts_service import translate_text

@app.route("/batch-translate", methods=["POST"])
def batch_translate():
    try:
        data = request.json
        texts = data.get("texts", [])  # List of sentences
        target_language = data.get("target_language", "en")
        
        if not texts:
            return jsonify({"success": False, "error": "No texts provided"})
        
        results = []
        for text in texts:
            success, translated = translate_text(text, target_language)
            results.append({
                "original": text,
                "translated": translated,
                "success": success
            })
        
        return jsonify({"success": True, "results": results})
    
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})
```

---

## Example 9: Add Sentence Complexity Level

```python
# Frontend: Analyze sentence complexity

const analyzeSentenceComplexity = (sentence) => {
  const length = sentence.length;
  let level = "Simple";
  
  if (length < 5) level = "Very Simple";
  else if (length < 15) level = "Simple";
  else if (length < 30) level = "Moderate";
  else if (length < 50) level = "Complex";
  else level = "Very Complex";
  
  return level;
};

// Use in UI
const complexityLevel = analyzeSentenceComplexity(sentence);
<p>Complexity: {complexityLevel}</p>
```

---

## Example 10: Add Voice Selection (Google TTS)

```python
# Extend translation_tts_service.py

def generate_speech_with_voice(
    text,
    language_code,
    voice_gender="NEUTRAL"
):
    """
    Generate speech with specific voice gender
    voice_gender: "NEUTRAL", "MALE", or "FEMALE"
    """
    try:
        if not google_tts_client:
            return False, "TTS service not available"
        
        input_text = texttospeech.SynthesisInput(text=text)
        
        gender_map = {
            "NEUTRAL": texttospeech.SsmlVoiceGender.NEUTRAL,
            "MALE": texttospeech.SsmlVoiceGender.MALE,
            "FEMALE": texttospeech.SsmlVoiceGender.FEMALE,
        }
        
        voice = texttospeech.VoiceSelectionParams(
            language_code=language_code,
            ssml_gender=gender_map.get(voice_gender, texttospeech.SsmlVoiceGender.NEUTRAL),
        )
        
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3
        )
        
        response = google_tts_client.synthesize_speech(
            input=input_text,
            voice=voice,
            audio_config=audio_config,
        )
        
        return True, response.audio_content
    
    except Exception as e:
        logger.error(f"Custom voice TTS error: {str(e)}")
        return False, b""
```

---

## Example 11: Persistent Storage (Save Translations)

```javascript
// Frontend: Save to localStorage

const handleSaveTranslation = () => {
  const item = {
    original: sentence,
    translated: translatedText,
    language: selectedLanguage,
    timestamp: new Date().toISOString()
  };
  
  // Get existing
  let saved = JSON.parse(localStorage.getItem('translations') || '[]');
  
  // Add new
  saved.push(item);
  
  // Save (keep only last 50)
  localStorage.setItem('translations', JSON.stringify(saved.slice(-50)));
  
  setStatusMessage("✓ Translation saved!");
};

// Load on component mount
useEffect(() => {
  const saved = JSON.parse(localStorage.getItem('translations') || '[]');
  console.log("Saved translations:", saved);
}, []);
```

---

## Example 12: Real-time Language Switching

```javascript
// Frontend: Switch language and re-translate on the fly

const [autoReTranslate, setAutoReTranslate] = useState(true);

const handleLanguageChange = async (newLanguage) => {
  setSelectedLanguage(newLanguage);
  
  // Auto-retranslate if feature enabled
  if (autoReTranslate && translatedText) {
    // Send new translation request with new language
    const response = await fetch("http://127.0.0.1:5000/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: sentence,
        target_language: newLanguage,
      }),
    });
    
    const data = await response.json();
    if (data.success) {
      setTranslatedText(data.translated_text);
    }
  }
};

// Add checkbox for this feature
<label>
  <input
    type="checkbox"
    checked={autoReTranslate}
    onChange={(e) => setAutoReTranslate(e.target.checked)}
  />
  Auto-retranslate on language change
</label>
```

---

## Example 13: Export Translations to CSV

```javascript
// Backend route for export

@app.route("/export-translations", methods=["POST"])
def export_translations():
    import csv
    from io import StringIO
    
    try:
        data = request.json
        translations = data.get("translations", [])
        
        # Create CSV content
        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=['Original', 'Translated', 'Language', 'Timestamp'])
        writer.writeheader()
        
        for t in translations:
            writer.writerow({
                'Original': t['original'],
                'Translated': t['translated'],
                'Language': t['language'],
                'Timestamp': t['timestamp']
            })
        
        # Return as file
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype="text/csv",
            as_attachment=True,
            download_name="translations.csv"
        )
    
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})
```

---

## Example 14: Rate Limiting (Prevent Abuse)

```python
from functools import wraps
from time import time

# Rate limit decorator
def rate_limit(max_calls=10, time_window=60):
    def decorator(f):
        calls = []
        
        @wraps(f)
        def wrapper(*args, **kwargs):
            now = time()
            calls_in_window = [c for c in calls if c > now - time_window]
            
            if len(calls_in_window) >= max_calls:
                return jsonify({"success": False, "error": "Rate limit exceeded"}), 429
            
            calls.clear()
            calls.extend(calls_in_window)
            calls.append(now)
            
            return f(*args, **kwargs)
        
        return wrapper
    return decorator

# Apply to routes
@app.route("/translate-and-speak-json", methods=["POST"])
@rate_limit(max_calls=5, time_window=60)  # 5 calls per 60 seconds
def translate_and_speak_json():
    # ... existing code ...
```

---

## Example 15: Webhook for External Systems

```python
# Send translation to external service

import requests

def send_to_external_service(text, translated_text, language):
    """
    Send translation to external service (e.g., logging, analytics)
    """
    try:
        payload = {
            "original": text,
            "translated": translated_text,
            "language": language,
            "timestamp": datetime.now().isoformat()
        }
        
        response = requests.post(
            "https://your-external-service.com/webhook",
            json=payload,
            timeout=5
        )
        
        if response.status_code != 200:
            logger.warning(f"Webhook failed: {response.text}")
    
    except Exception as e:
        logger.error(f"Webhook error: {str(e)}")

# Use in translate route
@app.route("/translate-and-speak-json", methods=["POST"])
def translate_and_speak_json():
    # ... existing code ...
    
    if data.success:
        # NEW: Send to webhook
        send_to_external_service(
            text,
            data['translated_text'],
            data['language']
        )
    
    # ... rest of code ...
```

---

## Tips for Customization

1. **Always backup** before making changes
2. **Test incrementally** - make one change at a time
3. **Use version control** - commit changes
4. **Add logging** - helps with debugging
5. **Write comments** - future-you will thank you
6. **Test error cases** - empty input, invalid language, network errors
7. **Monitor performance** - check API call times

---

**These examples show how to extend the base system. Mix and match based on your needs!**
