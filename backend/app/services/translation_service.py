"""
Universal Translation service supporting multiple providers.
"""
import requests
from typing import Optional

try:
    from deep_translator import GoogleTranslator as DeepGoogleTranslator
    DEEP_TRANSLATOR_AVAILABLE = True
except ImportError:
    DEEP_TRANSLATOR_AVAILABLE = False


class TranslationService:
    def __init__(self, provider: str = "googletrans", api_key: str = ""):
        self.provider = provider.lower()
        self.api_key = api_key
        
        # Provider-specific configuration
        if self.provider == "googletrans":
            # Uses deep-translator library, no base_url needed
            self.base_url = None
        elif self.provider == "libretranslate":
            self.base_url = "https://libretranslate.com"
        elif self.provider == "mymemory":
            self.base_url = "https://api.mymemory.translated.net"
        elif self.provider == "google":
            self.base_url = "https://translation.googleapis.com/language/translate/v2"
        elif self.provider == "deepl":
            self.base_url = "https://api-free.deepl.com/v2"
        elif self.provider == "azure":
            self.base_url = "https://api.cognitive.microsofttranslator.com"
        else:
            # Default to googletrans (free)
            self.provider = "googletrans"
            self.base_url = None

    def translate(
        self, text: str, target_language: str, source_language: str = "auto"
    ) -> str:
        """
        Translate text from source to target language using configured provider.
        """
        if self.provider == "googletrans":
            return self._translate_googletrans(text, target_language, source_language)
        elif self.provider == "libretranslate":
            return self._translate_libretranslate(text, target_language, source_language)
        elif self.provider == "mymemory":
            return self._translate_mymemory(text, target_language, source_language)
        elif self.provider == "google":
            return self._translate_google(text, target_language, source_language)
        elif self.provider == "deepl":
            return self._translate_deepl(text, target_language, source_language)
        elif self.provider == "azure":
            return self._translate_azure(text, target_language, source_language)
        else:
            return text

    def _translate_googletrans(self, text: str, target_lang: str, source_lang: str) -> str:
        """Google Translate (free, no API key needed - uses deep-translator library)"""
        if not DEEP_TRANSLATOR_AVAILABLE:
            print("deep-translator library not installed. Install with: pip install deep-translator")
            return text
        
        try:
            # deep-translator GoogleTranslator
            translator = DeepGoogleTranslator(
                source=source_lang if source_lang != "auto" else "auto",
                target=target_lang
            )
            result = translator.translate(text)
            return result if result else text
        except Exception as e:
            print(f"deep-translator error: {e}")
            return text

    def _translate_libretranslate(self, text: str, target_lang: str, source_lang: str) -> str:
        """LibreTranslate free translation API"""
        # Map language codes to LibreTranslate format
        lang_map = {
            "auto": "auto",
            "en": "en",
            "es": "es",
            "fr": "fr",
            "de": "de",
            "zh": "zh",
            "yue": "zh",
            "ja": "ja",
            "ko": "ko",
            "ar": "ar",
            "ru": "ru",
            "pt": "pt",
            "hi": "hi",
            "bn": "bn",
            "it": "it",
            "nl": "nl",
            "tr": "tr",
            "vi": "vi",
            "th": "th",
            "pl": "pl",
            "sv": "sv",
        }

        source = lang_map.get(source_lang, "auto")
        target = lang_map.get(target_lang, "en")

        url = f"{self.base_url}/translate"
        payload = {
            "q": text,
            "source": source,
            "target": target,
            "format": "text"
        }
        
        # Add API key if provided (for self-hosted instances)
        if self.api_key:
            payload["api_key"] = self.api_key

        try:
            response = requests.post(url, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return result.get("translatedText", text)
            else:
                print(f"LibreTranslate error: {response.status_code} {response.text}")
                return text
        except Exception as e:
            print(f"LibreTranslate error: {e}")
            return text

    def _translate_mymemory(self, text: str, target_lang: str, source_lang: str) -> str:
        """MyMemory free translation (no API key needed)"""
    def _translate_mymemory(self, text: str, target_lang: str, source_lang: str) -> str:
        """MyMemory free translation (no API key needed)"""
        # Map language codes
        lang_map = {
            "auto": "auto",
            "en": "en",
            "es": "es",
            "fr": "fr",
            "de": "de",
            "zh": "zh",
            "yue": "zh",
            "ja": "ja",
            "ko": "ko",
            "ar": "ar",
            "ru": "ru",
            "pt": "pt",
            "hi": "hi",
            "bn": "bn",
            "it": "it",
            "nl": "nl",
            "tr": "tr",
            "vi": "vi",
            "th": "th",
            "pl": "pl",
            "sv": "sv",
        }

        source = lang_map.get(source_lang, "auto")
        target = lang_map.get(target_lang, "en")
        langpair = f"{source}|{target}"

        url = f"{self.base_url}/get"
        params = {"q": text, "langpair": langpair}

        try:
            response = requests.get(url, params=params, timeout=30)
            if response.status_code == 200:
                result = response.json()
                if result.get("responseStatus") == 200 and "responseData" in result:
                    return result["responseData"].get("translatedText", text)
            return text
        except Exception as e:
            print(f"MyMemory error: {e}")
            return text

    def _translate_google(self, text: str, target_lang: str, source_lang: str) -> str:
        """Google Cloud Translation API"""
        if not self.api_key:
            print("Google Translate requires API key")
            return text
        
        url = f"{self.base_url}"
        params = {
            "key": self.api_key,
            "q": text,
            "target": target_lang,
        }
        if source_lang != "auto":
            params["source"] = source_lang

        try:
            response = requests.post(url, params=params, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return result["data"]["translations"][0]["translatedText"]
            return text
        except Exception as e:
            print(f"Google Translate error: {e}")
            return text

    def _translate_deepl(self, text: str, target_lang: str, source_lang: str) -> str:
        """DeepL Translation API"""
        if not self.api_key:
            print("DeepL requires API key")
            return text
        
        # DeepL uses uppercase language codes
        target = target_lang.upper()
        if target == "EN":
            target = "EN-US"
        
        url = f"{self.base_url}/translate"
        headers = {"Authorization": f"DeepL-Auth-Key {self.api_key}"}
        data = {
            "text": [text],
            "target_lang": target,
        }
        if source_lang != "auto":
            data["source_lang"] = source_lang.upper()

        try:
            response = requests.post(url, headers=headers, data=data, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return result["translations"][0]["text"]
            return text
        except Exception as e:
            print(f"DeepL error: {e}")
            return text

    def _translate_azure(self, text: str, target_lang: str, source_lang: str) -> str:
        """Azure Cognitive Services Translation"""
        if not self.api_key:
            print("Azure Translator requires API key")
            return text
        
        url = f"{self.base_url}/translate"
        params = {"api-version": "3.0", "to": target_lang}
        if source_lang != "auto":
            params["from"] = source_lang
        
        headers = {
            "Ocp-Apim-Subscription-Key": self.api_key,
            "Content-Type": "application/json",
        }
        body = [{"text": text}]

        try:
            response = requests.post(url, params=params, headers=headers, json=body, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return result[0]["translations"][0]["text"]
            return text
        except Exception as e:
            print(f"Azure Translator error: {e}")
            return text
