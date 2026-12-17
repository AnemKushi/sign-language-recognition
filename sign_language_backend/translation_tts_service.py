"""
Translation and Text-to-Speech Service Module
Handles multilingual translation and audio generation
"""

import os
from typing import Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ------ INITIALIZATION ------
# Try to initialize translation services
google_tts_client = None

# Try deep-translator (reliable, no API key needed)
try:
    from deep_translator import GoogleTranslator
    translation_available = True
    logger.info("Using deep-translator for translation")
except ImportError:
    GoogleTranslator = None
    translation_available = False
    logger.warning("deep-translator not installed. Install with: pip install deep-translator")

try:
    from google.cloud import texttospeech
    google_tts_client = texttospeech.TextToSpeechClient()
    logger.info("Google Cloud Text-to-Speech initialized successfully")
except Exception as e:
    logger.warning(f"Google Cloud TTS not available: {e}. Will use pyttsx3 for audio generation.")
    google_tts_client = None

# Initialize pyttsx3 for fallback TTS
try:
    import pyttsx3
    tts_engine = pyttsx3.init()
    tts_engine.setProperty('rate', 150)  # Speed of speech
    tts_engine.setProperty('volume', 0.9)  # Volume 0-1
    pyttsx3_available = True
except Exception as e:
    logger.warning(f"pyttsx3 not available: {e}")
    tts_engine = None
    pyttsx3_available = False

# Initialize gTTS (Google Text-to-Speech) - better multilingual support
try:
    from gtts import gTTS
    gtts_available = True
    logger.info("gTTS (Google Text-to-Speech) initialized successfully")
except Exception as e:
    logger.warning(f"gTTS not available: {e}")
    gtts_available = False


# ------ SUPPORTED LANGUAGES ------
LANGUAGES = {
    'en': {'name': 'English', 'code': 'en', 'tts_lang': 'en-US'},
    'es': {'name': 'Spanish', 'code': 'es', 'tts_lang': 'es-ES'},
    'fr': {'name': 'French', 'code': 'fr', 'tts_lang': 'fr-FR'},
    'de': {'name': 'German', 'code': 'de', 'tts_lang': 'de-DE'},
    'hi': {'name': 'Hindi', 'code': 'hi', 'tts_lang': 'hi-IN'},
    'te': {'name': 'Telugu', 'code': 'te', 'tts_lang': 'te-IN'},
    'ja': {'name': 'Japanese', 'code': 'ja', 'tts_lang': 'ja-JP'},
    'zh-CN': {'name': 'Chinese (Simplified)', 'code': 'zh-CN', 'tts_lang': 'zh-CN'},
    'pt': {'name': 'Portuguese', 'code': 'pt', 'tts_lang': 'pt-BR'},
    'ru': {'name': 'Russian', 'code': 'ru', 'tts_lang': 'ru-RU'},
}


# ------ TRANSLATION FUNCTION ------
def translate_text(text: str, target_language: str) -> Tuple[bool, str]:
    """
    Translate text to target language using deep-translator (no API key needed).
    
    Args:
        text (str): Text to translate
        target_language (str): Target language code (e.g., 'es', 'fr', 'hi')
    
    Returns:
        Tuple (success: bool, translated_text: str)
    """
    try:
        # Validation
        if not text or not text.strip():
            return False, "No text provided"
        
        if target_language not in LANGUAGES:
            return False, f"Language '{target_language}' not supported"
        
        # If target is English, return original (no translation needed)
        if target_language == 'en':
            return True, text
        
        # Use deep-translator for translation
        if not translation_available or not GoogleTranslator:
            logger.warning("Translation service unavailable. Returning original text.")
            return True, text
        
        try:
            # Translate using deep-translator
            translator = GoogleTranslator(source='en', target=target_language)
            translated_text = translator.translate(text)
            
            logger.info(f"Translated '{text}' to {target_language}: '{translated_text}'")
            return True, translated_text
        
        except Exception as e:
            logger.error(f"deep-translator error: {str(e)}")
            logger.warning("Translation failed, returning original text")
            return True, text  # Return original text as fallback
    
    except Exception as e:
        logger.error(f"Translation error: {str(e)}")
        return False, f"Translation failed: {str(e)}"


# ------ TEXT-TO-SPEECH FUNCTION (Google Cloud) ------
def generate_speech_google(text: str, language_code: str) -> Tuple[bool, str, bytes]:
    """
    Generate speech using Google Cloud Text-to-Speech API.
    
    Args:
        text (str): Text to convert to speech
        language_code (str): Language code (e.g., 'en-US', 'es-ES')
    
    Returns:
        Tuple (success: bool, message: str, audio_content: bytes)
    """
    try:
        if not text or not text.strip():
            return False, "No text provided", b""
        
        if not google_tts_client:
            return False, "Google TTS service not available", b""
        
        try:
            from google.cloud import texttospeech
            
            # Build the text-to-speech request
            input_text = texttospeech.SynthesisInput(text=text)
            
            voice = texttospeech.VoiceSelectionParams(
                language_code=language_code,
                ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL,
            )
            
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3
            )
            
            # Call the API
            response = google_tts_client.synthesize_speech(
                input=input_text,
                voice=voice,
                audio_config=audio_config,
            )
            
            logger.info(f"Generated speech for: {text} in {language_code}")
            return True, "Speech generated successfully", response.audio_content
        except Exception as e:
            logger.error(f"Google TTS API error: {str(e)}")
            return False, f"Google TTS failed: {str(e)}", b""
    
    except Exception as e:
        logger.error(f"Google TTS error: {str(e)}")
        return False, f"Google TTS failed: {str(e)}", b""


# ------ TEXT-TO-SPEECH FUNCTION (Fallback - pyttsx3) ------
def generate_speech_pyttsx3(text: str, language_code: str, output_path: str) -> Tuple[bool, str]:
    """
    Generate speech using pyttsx3 (offline, works without API key).
    Saves MP3 file locally.
    
    Args:
        text (str): Text to convert to speech
        language_code (str): Language code (e.g., 'en-US', 'es-ES')
        output_path (str): Path to save the MP3 file
    
    Returns:
        Tuple (success: bool, message: str)
    """
    try:
        if not text or not text.strip():
            return False, "No text provided"
        
        if not pyttsx3_available or not tts_engine:
            return False, "pyttsx3 not available"
        
        # Set language (pyttsx3 support is limited, but we try)
        try:
            tts_engine.setProperty('rate', 150)
            tts_engine.save_to_file(text, output_path)
            tts_engine.runAndWait()
            logger.info(f"Generated speech (pyttsx3) for: {text} -> {output_path}")
            return True, f"Speech saved to {output_path}"
        except Exception as e:
            logger.error(f"pyttsx3 error: {str(e)}")
            return False, f"pyttsx3 TTS failed: {str(e)}"
    
    except Exception as e:
        logger.error(f"Fallback TTS error: {str(e)}")
        return False, f"Fallback TTS failed: {str(e)}"


# ------ TEXT-TO-SPEECH FUNCTION (gTTS - Google Text-to-Speech) ------
def generate_speech_gtts(text: str, language_code: str, output_path: str) -> Tuple[bool, str]:
    """
    Generate speech using gTTS (Google Text-to-Speech).
    Supports Hindi and many other languages.
    
    Args:
        text (str): Text to convert to speech
        language_code (str): Language code (e.g., 'en', 'hi', 'es')
        output_path (str): Path to save the MP3 file
    
    Returns:
        Tuple (success: bool, message: str)
    """
    try:
        if not text or not text.strip():
            return False, "No text provided"
        
        if not gtts_available:
            return False, "gTTS not available"
        
        try:
            from gtts import gTTS
            import time
            
            # Create gTTS object
            tts = gTTS(text=text, lang=language_code, slow=False)
            
            # Save to file
            tts.save(output_path)
            
            logger.info(f"Generated speech (gTTS) for: {text} -> {output_path} (lang: {language_code})")
            return True, f"Speech saved to {output_path}"
            
        except Exception as e:
            logger.error(f"gTTS error: {str(e)}")
            return False, f"gTTS TTS failed: {str(e)}"
    
    except Exception as e:
        logger.error(f"gTTS error: {str(e)}")
        return False, f"gTTS TTS failed: {str(e)}"


# ------ UNIFIED TRANSLATE & SPEAK FUNCTION ------
def translate_and_synthesize(
    text: str,
    target_language: str,
    use_google_tts: bool = True
) -> Tuple[bool, dict]:
    """
    Translate text and generate speech in one function call.
    
    Args:
        text (str): Text to translate and convert to speech
        target_language (str): Target language code
        use_google_tts (bool): Use Google TTS if available, else pyttsx3
    
    Returns:
        Tuple (success: bool, result_data: dict)
            result_data contains:
            - translated_text: The translated text
            - audio_bytes: Binary audio data (if Google TTS)
            - audio_path: Path to saved audio file (if pyttsx3)
            - audio_base64: Base64 encoded audio (if pyttsx3)
            - language_name: Human-readable language name
            - message: Status message
    """
    result = {
        'translated_text': '',
        'audio_bytes': None,
        'audio_path': None,
        'audio_base64': None,
        'language_name': LANGUAGES.get(target_language, {}).get('name', 'Unknown'),
        'message': '',
        'success': False
    }
    
    try:
        # Step 1: Translate
        trans_success, translated_text = translate_text(text, target_language)
        if not trans_success:
            result['message'] = translated_text
            return False, result
        
        result['translated_text'] = translated_text
        
        # Step 2: Get TTS language codes
        # For gTTS, use simple language codes (e.g., 'hi' not 'hi-IN')
        lang_code_simple = target_language.split('-')[0] if target_language != 'zh-CN' else 'zh'
        tts_lang_code = LANGUAGES.get(target_language, {}).get('tts_lang', 'en-US')
        
        # Step 3: Generate speech using gTTS (supports Hindi and all languages)
        output_path = f"audio_output_{target_language}_{int(__import__('time').time())}.mp3"
        success, message = generate_speech_gtts(
            translated_text,
            lang_code_simple,
            output_path
        )
        
        if success and __import__('os').path.exists(output_path):
            # Read file and convert to base64
            try:
                import base64
                file_size = __import__('os').path.getsize(output_path)
                logger.info(f"Audio file size: {file_size} bytes")
                
                with open(output_path, 'rb') as f:
                    audio_bytes = f.read()
                    result['audio_base64'] = base64.b64encode(audio_bytes).decode('utf-8')
                result['audio_path'] = output_path
                result['success'] = True
                result['message'] = f"Speech generated: {file_size} bytes"
                logger.info(f"Successfully encoded audio to base64: {len(result['audio_base64'])} chars")
            except Exception as e:
                logger.error(f"Error reading audio file: {str(e)}")
                result['message'] = f"Generated audio but could not read file: {str(e)}"
                result['success'] = False
        else:
            result['message'] = message
            result['success'] = success
        
        return result['success'], result
    
    except Exception as e:
        logger.error(f"Translate and synthesize error: {str(e)}")
        result['message'] = f"Error: {str(e)}"
        result['success'] = False
        return False, result


# ------ GET AVAILABLE LANGUAGES ------
def get_available_languages() -> dict:
    """
    Return list of supported languages.
    
    Returns:
        dict: Dictionary of language codes and names
    """
    return {code: lang['name'] for code, lang in LANGUAGES.items()}
