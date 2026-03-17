import os
from pathlib import Path
from dataclasses import dataclass
from dotenv import load_dotenv

# Load .env file from backend directory
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


@dataclass
class Settings:
    assemblyai_api_key: str
    translation_provider: str
    translation_api_key: str
    tts_provider: str
    tts_api_key: str
    allowed_origins: str


def load_settings() -> Settings:
    return Settings(
        assemblyai_api_key=os.getenv("ASSEMBLYAI_API_KEY", ""),
        translation_provider=os.getenv("TRANSLATION_PROVIDER", "googletrans"),
        translation_api_key=os.getenv("TRANSLATION_API_KEY", ""),
        tts_provider=os.getenv("TTS_PROVIDER", "elevenlabs"),
        tts_api_key=os.getenv("TTS_API_KEY", ""),
        allowed_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:5173"),
    )
