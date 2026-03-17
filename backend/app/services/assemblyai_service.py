"""
AssemblyAI streaming service for real-time speech-to-text.
"""
import asyncio
import json
import base64
from typing import Optional, Callable
import websockets
from websockets.exceptions import WebSocketException


class AssemblyAIStreamingService:
    def __init__(self, api_key: str, language_code: Optional[str] = None):
        self.api_key = api_key
        self.language_code = language_code
        self.ws = None
        self.on_transcript_callback = None
        self.listen_task = None

    async def start(self, on_transcript: Callable[[str, bool], None]):
        """
        Start streaming connection to AssemblyAI.
        on_transcript(text, is_final) is called for each transcript update.
        """
        if not self.api_key:
            print("Warning: AssemblyAI API key not configured")
            return

        self.on_transcript_callback = on_transcript

        try:
            # Connect to AssemblyAI real-time endpoint
            url = f"wss://api.assemblyai.com/v2/realtime/ws?sample_rate=16000"
            
            extra_headers = {
                "Authorization": self.api_key
            }
            
            self.ws = await websockets.connect(url, extra_headers=extra_headers)
            print("AssemblyAI streaming connected")
            
            # Start listening for responses
            self.listen_task = asyncio.create_task(self._listen())
            
        except Exception as e:
            print(f"Error connecting to AssemblyAI: {e}")
            self.ws = None

    async def send_audio(self, audio_data: bytes):
        """Send raw PCM audio bytes to AssemblyAI."""
        if self.ws and audio_data:
            try:
                # AssemblyAI expects base64-encoded audio in JSON format
                audio_b64 = base64.b64encode(audio_data).decode('utf-8')
                message = json.dumps({"audio_data": audio_b64})
                await self.ws.send(message)
            except WebSocketException as e:
                print(f"Error sending audio to AssemblyAI: {e}")
            except Exception as e:
                print(f"Unexpected error sending audio: {e}")

    async def stop(self):
        """Close the AssemblyAI connection."""
        if self.listen_task:
            self.listen_task.cancel()
            try:
                await self.listen_task
            except asyncio.CancelledError:
                pass
        
        if self.ws:
            try:
                await self.ws.close()
                print("AssemblyAI streaming stopped")
            except Exception as e:
                print(f"Error closing AssemblyAI connection: {e}")
            finally:
                self.ws = None

    async def _listen(self):
        """Listen for messages from AssemblyAI."""
        try:
            async for message in self.ws:
                try:
                    data = json.loads(message)
                    message_type = data.get('message_type')
                    
                    if message_type == 'FinalTranscript':
                        text = data.get('text', '')
                        if text and self.on_transcript_callback:
                            await self.on_transcript_callback(text, True)
                    
                    elif message_type == 'PartialTranscript':
                        text = data.get('text', '')
                        if text and self.on_transcript_callback:
                            await self.on_transcript_callback(text, False)
                    
                    elif message_type == 'SessionBegins':
                        print(f"AssemblyAI session started: {data}")
                    
                    elif message_type == 'SessionTerminated':
                        print("AssemblyAI session terminated")
                        break
                        
                except json.JSONDecodeError:
                    print(f"Invalid JSON from AssemblyAI: {message}")
                except Exception as e:
                    print(f"Error processing AssemblyAI message: {e}")
                    
        except WebSocketException as e:
            print(f"WebSocket error in AssemblyAI listener: {e}")
        except asyncio.CancelledError:
            print("AssemblyAI listener cancelled")
        except Exception as e:
            print(f"Unexpected error in AssemblyAI listener: {e}")
