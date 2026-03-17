# Deployment Guide

## Frontend Deployment

### Vercel / Netlify (Static Hosting)

1. Build the frontend:
   ```
   cd frontend
   npm run build
   ```
2. Deploy the `dist` folder to Vercel, Netlify, or any static host.
3. Set environment variables on the hosting platform:
   - `VITE_API_BASE`: URL of your backend API (e.g., https://api.yourapp.com)
   - `VITE_WS_URL`: WebSocket URL (e.g., wss://api.yourapp.com/ws/stream)

## Backend Deployment

### Heroku

1. Add a `Procfile`:
   ```
   web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
2. Set environment variables:
   - `ASSEMBLYAI_API_KEY` (for streaming STT mode)
   - `ELEVENLABS_API_KEY` (optional, for premium TTS)
   - `ALLOWED_ORIGINS` (comma-separated, e.g., https://yourapp.vercel.app)

3. Deploy:
   ```
   git push heroku main
   ```

### Google Cloud Run

1. Create a `Dockerfile`:
   ```dockerfile
   FROM python:3.11-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY . .
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
   ```
2. Build and deploy:
   ```
   gcloud builds submit --tag gcr.io/PROJECT_ID/voice-translator
   gcloud run deploy voice-translator --image gcr.io/PROJECT_ID/voice-translator --platform managed
   ```
3. Set environment variables in Cloud Run console.

### Render / Fly.io

Similar steps: provide a start command, set environment variables, and deploy.

## TLS and API Keys

- Always use HTTPS/TLS for production.
- Never expose API keys in the frontend.
- Use environment variables on the server for all credentials.
