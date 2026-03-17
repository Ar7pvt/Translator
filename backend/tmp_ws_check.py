import asyncio
import json
import websockets


async def main():
    uri = "ws://127.0.0.1:8000/ws/stream"
    async with websockets.connect(uri) as ws:
        await ws.send(
            json.dumps(
                {
                    "type": "config",
                    "source_language": "en",
                    "target_language": "es",
                }
            )
        )
        try:
            message = await asyncio.wait_for(ws.recv(), timeout=5)
            print(message)
        except Exception as exc:
            print(f"NO_IMMEDIATE_MESSAGE: {exc}")


if __name__ == "__main__":
    asyncio.run(main())
