# AssemblyAI Streaming STT

This project uses AssemblyAI for real-time speech-to-text streaming. The integration is fully implemented in `app/services/assemblyai_service.py`.

## Setup

1. **Get API Key**
   - Sign up at https://www.assemblyai.com/
   - Get your API key from https://www.assemblyai.com/dashboard
   - Add to `backend/.env`:
     ```
     ASSEMBLYAI_API_KEY=your_api_key_here
     ```

2. **Usage Modes**
   - **Local Mode** (default): Uses browser Web Speech API, no AssemblyAI needed
   - **Streaming Mode**: Uncheck "Local Only" in UI to enable AssemblyAI streaming

## How It Works

### WebSocket Connection
The service connects to AssemblyAI's real-time endpoint:
```
wss://api.assemblyai.com/v2/realtime/ws?sample_rate=16000
```

### Audio Format
- **Sample Rate**: 16kHz
- **Encoding**: PCM (raw audio bytes)
- **Transmission**: Base64-encoded JSON messages

### Message Flow

1. **Client → Backend WebSocket**
   - Config: `{type: "config", source_language: "en", target_language: "es"}`
   - Audio chunks: Raw PCM bytes

2. **Backend → AssemblyAI**
   - Audio: `{"audio_data": "<base64>"}`

3. **AssemblyAI → Backend**
   - Partial: `{message_type: "PartialTranscript", text: "..."}`
   - Final: `{message_type: "FinalTranscript", text: "..."}`

4. **Backend → Client**
   - Source: `{type: "source_transcript", text: "..."}`
   - Translated: `{type: "target_transcript", text: "..."}`
   - Audio: `{type: "target_audio", audio_base64: "..."}`

## Implementation Details

### Key Methods

**`start(on_transcript)`**
- Establishes WebSocket connection to AssemblyAI
- Starts listening task for incoming transcripts
- Calls callback for each transcript (partial or final)

**`send_audio(audio_data)`**
- Encodes PCM audio to base64
- Sends to AssemblyAI in JSON format
- Handles connection errors gracefully

**`stop()`**
- Cancels listening task
- Closes WebSocket connection
- Cleans up resources

### Error Handling
- Connection failures: Logged, graceful fallback
- Invalid JSON: Logged, processing continues
- WebSocket errors: Logged, reconnection may be needed

## Testing

Test streaming mode:
1. Start backend with valid AssemblyAI API key
2. Open frontend (http://localhost:5173)
3. Uncheck "Local Only" mode
4. Click record and speak
5. Watch real-time transcripts appear

## Quotas & Limits

- **Free Tier**: Limited hours/month
- **Paid Tiers**: Higher quotas and features
- Check usage: https://www.assemblyai.com/dashboard

## Troubleshooting

**No transcripts appearing**
- Verify API key is set correctly
- Check browser console for WebSocket errors
- Verify microphone permissions granted
- Check backend logs for connection issues

**Poor transcription quality**
- Ensure audio is 16kHz sample rate
- Check microphone quality
- Reduce background noise
- Speak clearly and at moderate pace

**Connection timeouts**
- Check network connectivity
- Verify firewall allows WebSocket connections
- Try increasing timeout in service configuration

## API Documentation

Official AssemblyAI docs: https://www.assemblyai.com/docs/speech-to-text/streaming
