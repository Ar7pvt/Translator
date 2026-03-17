"""
Universal Text-to-Speech service supporting multiple providers.
"""
import requests
from typing import Optional


class TTSService:
    def __init__(self, provider: str = "elevenlabs", api_key: str = ""):
        self.provider = provider.lower()
        self.api_key = api_key
        
        # Provider-specific configuration
        if self.provider == "elevenlabs":
            self.base_url = "https://api.elevenlabs.io/v1"
        elif self.provider == "google":
            self.base_url = "https://texttospeech.googleapis.com/v1"
        elif self.provider == "azure":
            self.base_url = "https://cognitiveservices.azure.com/sts/v1.0"
        elif self.provider == "aws":
            self.base_url = "https://polly.amazonaws.com"
        else:
            # Default to ElevenLabs
            self.provider = "elevenlabs"
            self.base_url = "https://api.elevenlabs.io/v1"

    def synthesize(self, text: str, language_code: str) -> bytes:
        """
        Synthesize speech from text using configured provider.
        Returns audio bytes (MP3).
        """
        if self.provider == "elevenlabs":
            return self._synthesize_elevenlabs(text, language_code)
        elif self.provider == "google":
            return self._synthesize_google(text, language_code)
        elif self.provider == "azure":
            return self._synthesize_azure(text, language_code)
        elif self.provider == "aws":
            return self._synthesize_aws(text, language_code)
        else:
            return b''

    def _synthesize_elevenlabs(self, text: str, language_code: str) -> bytes:
        """ElevenLabs Text-to-Speech"""
        if not self.api_key:
            print("Warning: ElevenLabs API key not configured")
            return b''

    def _synthesize_elevenlabs(self, text: str, language_code: str) -> bytes:
        """ElevenLabs Text-to-Speech"""
        if not self.api_key:
            print("Warning: ElevenLabs API key not configured")
            return b''

        # Map language codes to ElevenLabs multilingual voice IDs
        voice_map = {
            "en": "EXAVITQu4vr4xnSDxMaL",  # Sarah - warm female
            "es": "pFZP5JQG7iQjIQuC4Bku",  # Lily - female Spanish
            "fr": "ThT5KcBeYPX3keUQqHPh",  # Dorothy - French accent
            "de": "yoZ06aMxZJJ28mfd3POQ",  # Sam - German
            "it": "EXAVITQu4vr4xnSDxMaL",
            "pt": "EXAVITQu4vr4xnSDxMaL",
            "ja": "EXAVITQu4vr4xnSDxMaL",
            "ko": "EXAVITQu4vr4xnSDxMaL",
            "zh": "EXAVITQu4vr4xnSDxMaL",
            "yue": "EXAVITQu4vr4xnSDxMaL",
            "ar": "EXAVITQu4vr4xnSDxMaL",
            "ru": "EXAVITQu4vr4xnSDxMaL",
            "hi": "EXAVITQu4vr4xnSDxMaL",
            "bn": "EXAVITQu4vr4xnSDxMaL",
            "nl": "EXAVITQu4vr4xnSDxMaL",
            "tr": "EXAVITQu4vr4xnSDxMaL",
            "vi": "EXAVITQu4vr4xnSDxMaL",
            "th": "EXAVITQu4vr4xnSDxMaL",
            "pl": "EXAVITQu4vr4xnSDxMaL",
            "sv": "EXAVITQu4vr4xnSDxMaL",
            "auto": "EXAVITQu4vr4xnSDxMaL",
        }

        voice_id = voice_map.get(language_code, "EXAVITQu4vr4xnSDxMaL")
        url = f"{self.base_url}/text-to-speech/{voice_id}"
        headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json",
        }
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            if response.status_code == 200:
                return response.content
            else:
                print(f"ElevenLabs TTS error: {response.status_code} {response.text}")
                return b''
        except Exception as e:
            print(f"Error calling ElevenLabs TTS: {e}")
            return b''

    def _synthesize_google(self, text: str, language_code: str) -> bytes:
        """Google Cloud Text-to-Speech"""
        if not self.api_key:
            print("Warning: Google TTS API key not configured")
            return b''
        
        url = f"{self.base_url}/text:synthesize"
        params = {"key": self.api_key}
        
        # Map language codes to Google voice names
        voice_map = {
            "en": "en-US-Neural2-A",
            "es": "es-ES-Neural2-A",
            "fr": "fr-FR-Neural2-A",
            "de": "de-DE-Neural2-A",
            "ja": "ja-JP-Neural2-A",
            "ko": "ko-KR-Neural2-A",
            "zh": "cmn-CN-Neural2-A",
            "it": "it-IT-Neural2-A",
            "pt": "pt-BR-Neural2-A",
            "ru": "ru-RU-Neural2-A",
            "ar": "ar-XA-Neural2-A",
            "hi": "hi-IN-Neural2-A",
            "nl": "nl-NL-Neural2-A",
            "tr": "tr-TR-Neural2-A",
        }
        
        voice_name = voice_map.get(language_code, "en-US-Neural2-A")
        payload = {
            "input": {"text": text},
            "voice": {"languageCode": language_code, "name": voice_name},
            "audioConfig": {"audioEncoding": "MP3"}
        }

        try:
            response = requests.post(url, params=params, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                import base64
                return base64.b64decode(result["audioContent"])
            return b''
        except Exception as e:
            print(f"Google TTS error: {e}")
            return b''

    def _synthesize_azure(self, text: str, language_code: str) -> bytes:
        """Azure Cognitive Services Text-to-Speech"""
        if not self.api_key:
            print("Warning: Azure TTS API key not configured")
            return b''
        
        # Azure requires region-specific endpoint
        url = f"{self.base_url}/issuetoken"
        headers = {
            "Ocp-Apim-Subscription-Key": self.api_key,
            "Content-Type": "application/ssml+xml"
        }
        
        voice_map = {
            "en": "en-US-AriaNeural",
            "es": "es-ES-ElviraNeural",
            "fr": "fr-FR-DeniseNeural",
            "de": "de-DE-KatjaNeural",
            "ja": "ja-JP-NanamiNeural",
            "zh": "zh-CN-XiaoxiaoNeural",
        }
        
        voice = voice_map.get(language_code, "en-US-AriaNeural")
        ssml = f"""<speak version='1.0' xml:lang='en-US'>
            <voice name='{voice}'>{text}</voice>
        </speak>"""

        try:
            response = requests.post(url, headers=headers, data=ssml, timeout=30)
            if response.status_code == 200:
                return response.content
            return b''
        except Exception as e:
            print(f"Azure TTS error: {e}")
            return b''

    def _synthesize_aws(self, text: str, language_code: str) -> bytes:
        """AWS Polly Text-to-Speech"""
        if not self.api_key:
            print("Warning: AWS Polly API key not configured")
            return b''
        
        # Note: AWS Polly requires boto3 library and AWS credentials
        # This is a placeholder - actual implementation needs boto3
        print("AWS Polly TTS requires boto3 library - not fully implemented")
        return b''
