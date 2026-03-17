# Configuration Notes

## API Keys Setup

### AssemblyAI
1. Sign up at https://www.assemblyai.com/
2. Get your API key from the dashboard
3. Set `ASSEMBLYAI_API_KEY` in `backend/.env`

### MyMemory Translation (Free)
No API key needed! The app uses MyMemory's free translation API which supports 20+ languages without registration.

### ElevenLabs (Text-to-Speech)
1. Sign up at https://elevenlabs.io/
2. Get your API key from https://elevenlabs.io/app/settings/api-keys
3. Set `ELEVENLABS_API_KEY` in `backend/.env`

The app uses ElevenLabs multilingual v2 model for high-quality voice synthesis in 20+ languages.

**Note**: Translation works without ElevenLabs, but you won't get audio output.

## Running the Application Locally

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate  # Windows
# or: source .venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your API keys
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
cp .env.example .env
# Edit .env if needed (defaults should work for local development)
npm run dev
```

Open http://localhost:5173 in your browser.

## VS Code Tasks

Use the built-in tasks to run both servers:
- `Ctrl+Shift+P` ? `Tasks: Run Task` ? `Run All Servers`

Or run individual servers:
- `Frontend Dev Server`
- `Backend Dev Server`

## Testing

### Frontend Tests
```bash
cd frontend
npm run test          # Unit tests
npm run test:e2e      # E2E tests (requires dev server running)
```

### Backend Tests
```bash
cd backend
.venv\Scripts\activate
pytest
```

## Browser Compatibility

- **Recommended**: Chrome/Edge (best support for Web Speech API)
- **Limited**: Firefox (Web Speech API not fully supported)
- **Safari**: Partial support

For unsupported browsers, the app will fall back to server-based STT.

## Troubleshooting

### Microphone access denied
- Check browser permissions
- Use HTTPS in production (required for microphone access)

### Backend connection errors
- Ensure backend is running on port 8000
- Check CORS settings in `backend/app/main.py`

### No translations appearing
- Check if MyMemory API is accessible (free service, no auth needed)
- Verify network connectivity
- Check backend logs for errors

### AssemblyAI streaming issues
- Verify your API key is set in `backend/.env`
- Check the key has not exceeded quota at https://www.assemblyai.com/dashboard
- Enable streaming mode by unchecking "Local Only" in the UI
- Default mode uses browser Web Speech API (no key needed)
