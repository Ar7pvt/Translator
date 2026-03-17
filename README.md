# Real-time Voice Language Translator

Single-page app with real-time speech transcription, translation, and text-to-speech playback. Supports both browser-based (Web Speech API) and server-based (AssemblyAI) transcription modes. Uses MyMemory for free translation and ElevenLabs for natural-sounding premium audio synthesis.

## Features
- Real-time or batch recording modes
- Live transcription and translation updates
- Audio playback of translated text
- Manual text input translation and TTS
- Local-only mode for browser STT and TTS
- Accessibility-first UI and keyboard controls

## Architecture
- Frontend: React + Vite (JavaScript)
- Backend: FastAPI (Python)
- Realtime transport: WebSocket (audio up, transcripts and audio down)

## Supported languages
English, Spanish, French, German, Mandarin Chinese, Cantonese, Japanese, Korean, Arabic, Russian, Portuguese, Hindi, Bengali, Italian, Dutch, Turkish, Vietnamese, Thai, Polish, Swedish.

## Local development

### Backend
1) Create a Python virtual environment and install dependencies.
2) Set environment variables (see backend/.env.example).
3) Run the server.

Example:
```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend
1) Install dependencies.
2) Set environment variables (see frontend/.env.example).
3) Run the dev server.

Example:
```
cd frontend
npm install
npm run dev
```

Open the app in your browser. The frontend defaults to the backend at http://localhost:8000.

## Environment configuration
Backend environment variables:
- ASSEMBLYAI_API_KEY (for streaming STT)
- ELEVENLABS_API_KEY (for premium TTS)
- ALLOWED_ORIGINS (default: http://localhost:5173)

Frontend environment variables:
- VITE_API_BASE (default: http://localhost:8000)
- VITE_WS_URL (default: ws://localhost:8000/ws/stream)

## Modes
- Real-time streaming: microphone audio is captured, downsampled to 16k PCM, streamed to backend, then transcribed, translated, and optionally synthesized to audio.
- Batch mode: record first, then upload the audio for transcription and translation.
- Local-only mode: uses Web Speech API and speech synthesis in the browser. Audio stays on device. Text translation still uses the backend unless disabled.

## API endpoints
- GET /api/health
- GET /api/languages
- POST /api/translate_text
- POST /api/tts
- POST /api/batch_transcribe
- WS /ws/stream

## Testing
Backend:
```
cd backend
pytest
```

Frontend:
```
cd frontend
npm run test
npm run test:e2e
```

## Deployment
- Frontend: deploy the frontend folder to a static host.
- Backend: deploy the backend folder to a Python host.
- Configure environment variables on the server and keep API keys private.

## Privacy and data retention
- Audio and transcripts are not persisted by default.
- No API keys are exposed to the browser.
- Local-only mode keeps audio on the client.

## Performance notes
- Real-time latency depends on network and provider speed.
- Use small audio chunk sizes and enable partial transcript updates for lower latency.
