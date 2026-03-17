import json
import base64
import asyncio
from typing import Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.config import load_settings
from app.languages import LANGUAGES
from app.services.assemblyai_service import AssemblyAIStreamingService
from app.services.translation_service import TranslationService
from app.services.tts_service import TTSService

settings = load_settings()

app = FastAPI(title="Voice Translator API")

# CORS
origins = settings.allowed_origins.split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
translation_service = TranslationService(
    provider=settings.translation_provider,
    api_key=settings.translation_api_key
)
tts_service = TTSService(
    provider=settings.tts_provider,
    api_key=settings.tts_api_key
)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/languages")
async def get_languages():
    return LANGUAGES


class TranslateTextRequest(BaseModel):
    text: str
    source_language: str
    target_language: str
    generate_audio: bool = False


@app.post("/api/translate_text")
async def translate_text(request: TranslateTextRequest):
    """Translate text and optionally generate TTS audio."""
    try:
        translated = translation_service.translate(
            request.text, request.target_language, request.source_language
        )

        audio_base64 = None
        if request.generate_audio:
            audio_bytes = tts_service.synthesize(translated, request.target_language)
            audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")

        return {"translated_text": translated, "audio_base64": audio_base64}
    except Exception as e:
        return {"error": str(e)}, 500


@app.post("/api/batch_transcribe")
async def batch_transcribe(
    audio: UploadFile = File(...),
    source_language: str = Form("auto"),
    target_language: str = Form("en"),
):
    """Upload audio file for batch transcription, translation, and TTS."""
    try:
        audio_bytes = await audio.read()

        # Placeholder: integrate AssemblyAI batch transcription or similar
        # For now, return mock data
        source_transcript = "[Batch transcription placeholder - integrate AssemblyAI batch API]"

        translated = translation_service.translate(
            source_transcript, target_language, source_language
        )

        audio_out = tts_service.synthesize(translated, target_language)
        audio_base64 = base64.b64encode(audio_out).decode("utf-8")

        return {
            "source_transcript": source_transcript,
            "target_transcript": translated,
            "audio_base64": audio_base64,
        }
    except Exception as e:
        return {"error": str(e)}, 500


@app.websocket("/ws/stream")
async def websocket_streaming(websocket: WebSocket):
    """
    WebSocket endpoint for real-time audio streaming.
    Client sends config, then streams raw PCM audio.
    Server returns transcripts and translated audio.
    """
    await websocket.accept()

    source_language = "auto"
    target_language = "en"
    assemblyai_service: Optional[AssemblyAIStreamingService] = None

    try:
        # Expect initial config message
        config_msg = await websocket.receive_text()
        config = json.loads(config_msg)
        if config.get("type") == "config":
            source_language = config.get("source_language", "auto")
            target_language = config.get("target_language", "en")

        # Initialize AssemblyAI streaming
        assemblyai_service = AssemblyAIStreamingService(
            api_key=settings.assemblyai_api_key,
            language_code=source_language if source_language != "auto" else None,
        )

        async def on_transcript(text: str, is_final: bool):
            """Callback when transcript arrives from AssemblyAI."""
            await websocket.send_json({"type": "source_transcript", "text": text})

            if is_final:
                # Translate
                translated = translation_service.translate(
                    text, target_language, source_language
                )
                await websocket.send_json(
                    {"type": "target_transcript", "text": translated}
                )

                # Generate TTS
                audio_bytes = tts_service.synthesize(translated, target_language)
                audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
                await websocket.send_json(
                    {"type": "target_audio", "audio_base64": audio_base64}
                )

        await assemblyai_service.start(on_transcript)

        # Stream audio from client
        while True:
            data = await websocket.receive_bytes()
            await assemblyai_service.send_audio(data)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({"type": "error", "message": str(e)})
    finally:
        if assemblyai_service:
            await assemblyai_service.stop()
        await websocket.close()
