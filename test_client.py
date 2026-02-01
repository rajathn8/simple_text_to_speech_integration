#!/usr/bin/env python3
"""Simple test client for the WebSocket TTS service."""

import asyncio
import json
import websockets


async def test_tts_service():
    """Test the text-to-speech WebSocket service."""
    uri = "ws://127.0.0.1:8001/ws"

    print(f"Connecting to {uri}...")

    async with websockets.connect(uri) as websocket:
        print("Connected!\n")

        # Test message
        test_message = "Hello! Can you tell me a brief fun fact?"
        print(f"Sending: {test_message}")

        await websocket.send(json.dumps({"text": test_message}))

        # Receive response
        response = await websocket.recv()

        if isinstance(response, bytes):
            # Save audio to file
            output_file = "response.mp3"
            with open(output_file, "wb") as f:
                f.write(response)
            print(f"\nSuccess! Audio saved to {output_file}")
            print(f"Audio size: {len(response)} bytes")
        else:
            # It's an error message
            error = json.loads(response)
            print(f"\nError: {error.get('error', 'Unknown error')}")


if __name__ == "__main__":
    asyncio.run(test_tts_service())
