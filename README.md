# Text-to-Speech WebSocket Service

A WebSocket service built with Python/FastAPI that accepts text, processes it through OpenAI's Chat Completions API, and returns synthesized audio from OpenAI's TTS API.

## Features

- **WebSocket-based communication** for real-time text-to-speech conversion
- **Multi-turn conversation support** with context maintained per connection
- **OpenAI GPT integration** for natural language processing
- **OpenAI TTS integration** for high-quality speech synthesis
- **System prompt optimized for spoken responses**

## Project Structure

```
simple_text_to_speech_integration/
├── src/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── websocket_handler.py # WebSocket connection handling
│   ├── config.py            # Configuration management
│   ├── services/
│   │   ├── __init__.py
│   │   ├── llm_service.py   # OpenAI Chat Completions integration
│   │   └── tts_service.py   # OpenAI TTS integration
│   └── models/
│       ├── __init__.py
│       └── schemas.py       # Pydantic models for messages
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_websocket.py
│   ├── test_llm_service.py
│   └── test_tts_service.py
├── requirements.txt
├── .env.example
├── test_client.py          # WebSocket test client
└── README.md
```

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd simple_text_to_speech_integration
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

## Configuration

Set the following environment variables (or add to `.env` file):

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | - | Your OpenAI API key |
| `LLM_MODEL` | No | `gpt-4o-mini` | Chat model to use |
| `TTS_MODEL` | No | `tts-1` | TTS model to use |
| `TTS_VOICE` | No | `alloy` | Voice for TTS (alloy, echo, fable, onyx, nova, shimmer) |

## Running the Server

Start the server with uvicorn:

```bash
uvicorn src.main:app --reload
```

The server will start at `http://localhost:8000`.

## API Endpoints

### Health Check
```
GET /health
```
Returns `{"status": "healthy"}` if the service is running.

### WebSocket Endpoint
```
WS /ws
```

**Client sends** (JSON):
```json
{"text": "Hello, how are you?"}
```

**Server responds** with binary audio data (MP3 format) or an error:
```json
{"error": "Error message here"}
```

## Usage Example

### Python Client

```python
import asyncio
import websockets
import json

async def test_tts():
    uri = "ws://localhost:8000/ws"
    async with websockets.connect(uri) as websocket:
        # Send a message
        await websocket.send(json.dumps({"text": "Hello, how are you today?"}))

        # Receive audio response
        audio_data = await websocket.recv()

        # Save to file
        with open("response.mp3", "wb") as f:
            f.write(audio_data)

        print("Audio saved to response.mp3")

asyncio.run(test_tts())
```

### websocat

```bash
# Install websocat: https://github.com/vi/websocat
websocat ws://localhost:8000/ws
# Then type: {"text": "Hello"}
# Binary audio data will be received
```

## Testing

### Unit Tests

```bash
pytest tests/ -v
```

### Live Integration Test

With the server running, test the full WebSocket flow:

```bash
python test_client.py
```

This will connect to the server, send a test message, and save the audio response to `response.mp3`.

## Architecture

1. **WebSocket Handler**: Manages connection lifecycle and conversation history
2. **LLM Service**: Calls OpenAI Chat Completions API with conversation context
3. **TTS Service**: Converts LLM response text to speech using OpenAI TTS API

The system maintains conversation history per WebSocket connection, enabling multi-turn conversations with context awareness. History is automatically cleared when the connection closes.

## Error Handling

The service handles errors gracefully:
- **Invalid JSON**: Returns error message, connection stays open
- **API errors**: Logged and returned as user-friendly messages
- **Connection errors**: Handled with proper cleanup

## License

MIT
