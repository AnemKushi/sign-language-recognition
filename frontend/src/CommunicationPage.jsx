import React, { useRef, useState, useEffect } from "react";
import "./App.css";

const CommunicationPage = () => {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const audioRef = useRef(null);

  // ===== STATE VARIABLES =====
  const [webcamOn, setWebcamOn] = useState(false);
  const [detectedText, setDetectedText] = useState("-");
  const [sentence, setSentence] = useState("");
  const [handVisible, setHandVisible] = useState(true);

  const [stablePrediction, setStablePrediction] = useState("");
  const [stableCount, setStableCount] = useState(0);
  const [cooldown, setCooldown] = useState(false);

  // NEW: Translation and TTS states
  const [availableLanguages, setAvailableLanguages] = useState({});
  const [selectedLanguage, setSelectedLanguage] = useState("es");
  const [translatedText, setTranslatedText] = useState("");
  const [isTranslating, setIsTranslating] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [statusMessage, setStatusMessage] = useState("");
  const [audioUrl, setAudioUrl] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");

  // ===== INITIALIZE: Fetch available languages =====
  useEffect(() => {
    const fetchLanguages = async () => {
      try {
        const response = await fetch("http://127.0.0.1:5000/get-languages");
        const data = await response.json();
        if (data.success) {
          setAvailableLanguages(data.languages);
        } else {
          setErrorMessage("Failed to fetch available languages");
        }
      } catch (error) {
        console.error("Error fetching languages:", error);
        setErrorMessage("Could not connect to language service");
      }
    };

    fetchLanguages();

    // Load available voices for Web Speech API
    if (window.speechSynthesis) {
      window.speechSynthesis.onvoiceschanged = () => {
        const voices = window.speechSynthesis.getVoices();
        console.log(`Loaded ${voices.length} speech synthesis voices`);
        voices.forEach((voice, index) => {
          console.log(`Voice ${index}: ${voice.name} (${voice.lang})`);
        });
      };
      // Trigger initial load
      window.speechSynthesis.getVoices();
    }
  }, []);

  // ===== CAMERA: START =====
  const handleStartCam = async () => {
    try {
      setErrorMessage("");
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      videoRef.current.srcObject = stream;
      setWebcamOn(true);
    } catch (err) {
      const errorMsg = `Error accessing webcam: ${err.message}`;
      setErrorMessage(errorMsg);
      alert(errorMsg);
    }
  };

  // ===== CAMERA: STOP =====
  const handleStopCam = () => {
    try {
      const stream = videoRef.current?.srcObject;
      const tracks = stream?.getTracks();
      if (tracks) tracks.forEach((track) => track.stop());

      videoRef.current.srcObject = null;
      setWebcamOn(false);
    } catch (error) {
      console.error("Error stopping camera:", error);
    }
  };

  // ===== PREDICTION: Capture and send frame to backend =====
  const captureFrame = async () => {
    if (!videoRef.current || !canvasRef.current || cooldown) return;

    const video = videoRef.current;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    ctx.drawImage(video, 0, 0);
    const imageData = canvas.toDataURL("image/jpeg");

    try {
      const response = await fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ image: imageData }),
      });

      const data = await response.json();

      if (data.prediction) {
        const newPrediction = data.prediction;
        setDetectedText(newPrediction); setHandVisible(data.hand);

        // Stability logic
        if (newPrediction === stablePrediction) {
          setStableCount((prev) => prev + 1);
        } else {
          setStablePrediction(newPrediction);
          setStableCount(0);
        }

        // Add letter to sentence after stable detection
        if (stableCount > 2 && newPrediction !== "-") {
          setSentence((prev) => prev + newPrediction);

          // Cooldown to prevent duplicate spam
          setCooldown(true);
          setTimeout(() => {
            setCooldown(false);
          }, 1000);

          setStableCount(0);
        }
      }
    } catch (error) {
      console.error("Error sending frame:", error);
      setErrorMessage("Error communicating with backend");
    }
  };

  // ===== AUTO CAPTURE LOOP =====
  useEffect(() => {
    let interval;
    if (webcamOn) {
      interval = setInterval(() => {
        captureFrame();
      }, 500);
    }
    return () => clearInterval(interval);
  }, [webcamOn, stablePrediction, stableCount, cooldown]);

  useEffect(() => {
    if (!webcamOn || handVisible) return;
    const timer = setTimeout(() => {
      setSentence((prev) => (prev && !prev.endsWith(" ") ? prev + " " : prev));
    }, 2500);
    return () => clearTimeout(timer);
  }, [webcamOn, handVisible]);

  const handleBackspace = () => {
    setSentence((prev) => prev.slice(0, -1));
  };

  // ===== CLEAR SENTENCE =====
  const handleClear = () => {
    setSentence("");
    setTranslatedText("");
    setAudioUrl(null);
    setStatusMessage("");
  };

  // ===== ADD SPACE BETWEEN WORDS =====
  const handleAddSpace = () => {
    setSentence((prev) => prev + " ");
  };

  // ===== NEW: TRANSLATE ONLY =====
  const handleTranslateOnly = async () => {
    if (!sentence.trim()) {
      setErrorMessage("Please form a sentence first");
      return;
    }

    setIsTranslating(true);
    setErrorMessage("");
    setStatusMessage("Translating...");

    try {
      const response = await fetch("http://127.0.0.1:5000/translate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: sentence,
          target_language: selectedLanguage,
        }),
      });

      const data = await response.json();

      if (data.success) {
        setTranslatedText(data.translated_text);
        setStatusMessage(`Translated to ${availableLanguages[selectedLanguage]}`);
      } else {
        setErrorMessage(data.error || "Translation failed");
        setStatusMessage("");
      }
    } catch (error) {
      console.error("Translation error:", error);
      setErrorMessage("Error connecting to translation service");
      setStatusMessage("");
    } finally {
      setIsTranslating(false);
    }
  };

  // ===== NEW: TRANSLATE + SPEAK (One button) =====
  const handleTranslateAndSpeak = async () => {
    if (!sentence.trim()) {
      setErrorMessage("Please form a sentence first");
      return;
    }

    setIsTranslating(true);
    setErrorMessage("");
    setStatusMessage("Translating...");

    try {
      const response = await fetch(
        "http://127.0.0.1:5000/translate-and-speak-json",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            text: sentence,
            target_language: selectedLanguage,
          }),
        }
      );

      const data = await response.json();

      if (data.success) {
        // Display translated text
        setTranslatedText(data.translated_text);
        setStatusMessage(`✓ Translated to ${availableLanguages[selectedLanguage]}`);

        // Play audio if available from backend
        if (data.audio_base64) {
          try {
            console.log("Decoding audio from backend...");
            const audioBlob = new Blob(
              [Uint8Array.from(atob(data.audio_base64), (c) => c.charCodeAt(0))],
              { type: `audio/${data.audio_format || "mp3"}` }
            );
            const url = URL.createObjectURL(audioBlob);
            setAudioUrl(url);

            // Auto-play audio
            if (audioRef.current) {
              audioRef.current.src = url;
              console.log("Playing audio...");
              audioRef.current.play().catch((err) => {
                console.warn("Auto-play failed:", err);
                setStatusMessage("⚠ Audio generated but could not auto-play. Click Play Audio button.");
              });
            }

            setStatusMessage(`✓ Audio ready (${data.audio_format || "mp3"}) - Playing...`);
          } catch (audioError) {
            console.error("Error processing audio:", audioError);
            setErrorMessage("Error processing audio: " + audioError.message);
          }
        } else {
          setStatusMessage("✓ Translation complete (no audio available)");
        }
      } else {
        setErrorMessage(data.error || "Translation failed");
        setStatusMessage("");
      }
    } catch (error) {
      console.error("Translate and speak error:", error);
      setErrorMessage("Error connecting to service");
      setStatusMessage("");
    } finally {
      setIsTranslating(false);
    }
  };

  // ===== AUDIO: Play with Web Speech API Fallback =====
  const handlePlayAudio = () => {
    if (audioRef.current && audioUrl) {
      // Try to play from audio file first
      audioRef.current.play().catch((err) => {
        console.warn("Audio file playback failed, using Web Speech API:", err);
        // Fallback to Web Speech API
        playWithWebSpeechAPI(translatedText);
      });
    } else if (translatedText) {
      // If no audio file, use Web Speech API directly
      console.log("No audio file, using Web Speech API");
      playWithWebSpeechAPI(translatedText);
    }
  };

  // ===== WEB SPEECH API FALLBACK =====
  const playWithWebSpeechAPI = (text) => {
    try {
      // Cancel any ongoing speech
      window.speechSynthesis.cancel();

      const utterance = new SpeechSynthesisUtterance(text);

      // Language mapping - try multiple codes for better compatibility
      const languageMap = {
        en: "en-US",
        es: "es-ES",
        fr: "fr-FR",
        de: "de-DE",
        hi: "hi-IN",  // Primary attempt
        te: "te",
        ja: "ja-JP",
        "zh-CN": "zh-CN",
        pt: "pt-BR",
        ru: "ru-RU",
      };

      const selectedLang = languageMap[selectedLanguage] || "en-US";
      console.log(`Setting language: ${selectedLanguage} → ${selectedLang}`);
      
      utterance.lang = selectedLang;
      utterance.rate = 1.0;
      utterance.pitch = 1.0;
      utterance.volume = 1.0;

      // Get all available voices
      const availableVoices = window.speechSynthesis.getVoices();
      console.log(`Available voices: ${availableVoices.length}`);
      
      // Try to find a voice for the selected language
      let matchingVoice = availableVoices.find(voice => 
        voice.lang.startsWith(selectedLang.split('-')[0])
      );
      
      // If no exact match, try different language code variations
      if (!matchingVoice && selectedLanguage === "hi") {
        // For Hindi, try just "hi" without region
        matchingVoice = availableVoices.find(voice => voice.lang === "hi");
      }
      
      // Last resort: check if language family matches
      if (!matchingVoice && selectedLanguage !== "en") {
        const langBase = selectedLang.split('-')[0];
        matchingVoice = availableVoices.find(voice => 
          voice.lang.split('-')[0].toLowerCase() === langBase.toLowerCase()
        );
      }
      
      if (matchingVoice) {
        console.log(`Using voice: ${matchingVoice.name} (${matchingVoice.lang})`);
        utterance.voice = matchingVoice;
      } else {
        console.warn(`No matching voice found for ${selectedLang}`);
        
        // For unsupported languages like Hindi, try to use English voice
        if (selectedLanguage !== "en") {
          console.log(`Attempting fallback: Speaking Hindi text in available voice`);
          const englishVoice = availableVoices.find(voice => 
            voice.lang.startsWith("en")
          );
          if (englishVoice) {
            utterance.voice = englishVoice;
            console.log(`Using English voice as fallback: ${englishVoice.name}`);
          }
        }
      }

      utterance.onstart = () => {
        console.log("Speech started");
        setStatusMessage("🔊 Speaking...");
      };

      utterance.onend = () => {
        console.log("Speech ended");
        setStatusMessage("✓ Speech complete");
      };

      utterance.onerror = (event) => {
        console.error("Speech error:", event.error);
        console.error("Error details:", event);
        
        // If Hindi fails, show helpful message
        if (selectedLanguage === "hi") {
          setErrorMessage(`⚠ Hindi audio not supported in this browser. Showing translation instead.`);
        } else {
          setErrorMessage(`⚠ Speech failed: ${event.error}`);
        }
        setStatusMessage("");
      };

      console.log("Speaking text:", text);
      window.speechSynthesis.speak(utterance);
    } catch (error) {
      console.error("Web Speech API error:", error);
      setErrorMessage("⚠ Audio error: " + error.message);
    }
  };

  // ===== RENDER =====
  return (
    <div className="communication-page">
      <div className="communication-section">
        {/* Camera Section */}
        <div className="camera-container">
          <video ref={videoRef} autoPlay muted className="video-feed" />
          <canvas ref={canvasRef} style={{ display: "none" }} />
        </div>

        {/* Camera Controls */}
        <div className="camera-controls">
          {!webcamOn ? (
            <button className="start-btn" onClick={handleStartCam}>
              Start Camera
            </button>
          ) : (
            <button className="stop-btn" onClick={handleStopCam}>
              Stop Camera
            </button>
          )}
        </div>

        {/* Live Detection */}
        <div className="detected-box">
          <h3>Current Detection:</h3>
          <p>{detectedText}</p>
        </div>

        {/* Formed Sentence */}
        <div className="sentence-box">
          <h3>Formed Sentence:</h3>
          <p>{sentence || "Waiting for input..."}</p>
          <div style={{ display: "flex", gap: "10px", marginTop: "10px", flexWrap: "wrap" }}>
            <button className="clear-btn" onClick={handleBackspace}>
              Backspace
            </button>
            <button className="clear-btn" onClick={handleClear}>
              Clear
            </button>
            {webcamOn && (
              <button
                className="space-btn"
                onClick={handleAddSpace}
                style={{
                  padding: "8px 16px",
                  backgroundColor: "#4CAF50",
                  color: "white",
                  border: "none",
                  borderRadius: "4px",
                  cursor: "pointer",
                  fontSize: "14px",
                  fontWeight: "bold",
                }}
              >
                + Add Space
              </button>
            )}
          </div>
        </div>

        {/* ===== NEW: Translation & TTS Section ===== */}
        <div className="output-container">
          {/* Language Selection */}
          <div className="translation">
            <label>Select Language: </label>
            <select
              value={selectedLanguage}
              onChange={(e) => {
                setSelectedLanguage(e.target.value);
                setTranslatedText("");
                setAudioUrl(null);
              }}
              disabled={isTranslating}
            >
              <option value="en">English (Original)</option>
              {Object.entries(availableLanguages)
                .filter(([code]) => code !== "en")
                .map(([code, name]) => (
                  <option key={code} value={code}>
                    {name}
                  </option>
                ))}
            </select>
          </div>

          {/* Action Buttons */}
          <div className="translation-buttons">
            <button
              className="translate-btn"
              onClick={handleTranslateOnly}
              disabled={!sentence.trim() || isTranslating}
            >
              {isTranslating ? "Translating..." : "Translate Text"}
            </button>

            <button
              className="audio-btn"
              onClick={handleTranslateAndSpeak}
              disabled={!sentence.trim() || isTranslating}
            >
              {isTranslating ? "Processing..." : "Translate & Speak"}
            </button>
          </div>

          {/* Translated Text Display */}
          {translatedText && (
            <div className="translated-box">
              <strong>Translated Text ({availableLanguages[selectedLanguage]}):</strong>
              <p>{translatedText}</p>
            </div>
          )}

          {/* Audio Player (Hidden but available) */}
          <audio ref={audioRef} controls style={{ marginTop: "10px" }} />

          {/* Manual Audio Play Button */}
          {audioUrl && (
            <div style={{ marginTop: "15px" }}>
              <button className="audio-btn" onClick={handlePlayAudio}>
                ▶ Play Audio
              </button>
            </div>
          )}

          {/* Status Messages */}
          {statusMessage && (
            <div
              style={{
                marginTop: "10px",
                padding: "10px",
                backgroundColor: "#d4edda",
                color: "#155724",
                borderRadius: "4px",
              }}
            >
              {statusMessage}
            </div>
          )}

          {/* Error Messages */}
          {errorMessage && (
            <div
              style={{
                marginTop: "10px",
                padding: "10px",
                backgroundColor: "#f8d7da",
                color: "#721c24",
                borderRadius: "4px",
              }}
            >
              ⚠ {errorMessage}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CommunicationPage;
