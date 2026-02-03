# Text-to-Speech WebSocket Service

**Rajath Rao** | [LinkedIn](https://www.linkedin.com/in/rajathn8/) | +44 7415 474312

A WebSocket service built with Python/FastAPI that accepts text, processes it through OpenAI's Chat Completions API, and returns synthesized audio from OpenAI's TTS API.

## Features

- **WebSocket-based communication** for real-time text-to-speech conversion
- **Multi-turn conversation support** with context maintained per connection
- **OpenAI GPT integration** for natural language processing
- **OpenAI TTS integration** for high-quality speech synthesis
- **Interactive demo page** at `/ws-test`
- **REST API endpoints** for chat and TTS

## Project Structure

```
simple_text_to_speech_integration/
├── src/
│   ├── __init__.py
│   ├── main.py           # FastAPI app with WebSocket & REST endpoints
│   ├── services.py       # OpenAI LLM & TTS service
│   ├── config.py         # Configuration management
│   └── static/
│       └── index.html    # Interactive demo page
├── tests/
│   ├── __init__.py
│   ├── test_main.py      # Endpoint tests
│   └── test_services.py  # Service tests
├── requirements.txt
├── Procfile              # Railway/Heroku deployment
├── railway.json          # Railway configuration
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
   export OPENAI_API_KEY=your_api_key_here
   # Or create a .env file with: OPENAI_API_KEY=your_api_key_here
   ```

## Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | - | Your OpenAI API key |
| `LLM_MODEL` | No | `gpt-4o-mini` | Chat model to use |
| `LLM_MAX_TOKENS` | No | `500` | Max tokens for response |
| `LLM_TEMPERATURE` | No | `0.7` | Temperature for generation |
| `TTS_MODEL` | No | `tts-1` | TTS model to use |
| `TTS_VOICE` | No | `alloy` | Voice (alloy, echo, fable, onyx, nova, shimmer) |
| `API_TIMEOUT` | No | `30.0` | API timeout in seconds |

## Running the Server

```bash
uvicorn src.main:app --reload
```

The server starts at `http://localhost:8000`.

## API Endpoints

### Health Check
```
GET /health
```
Returns status and API key configuration state.

### Interactive Demo
```
GET /ws-test
```
Opens the interactive WebSocket demo page.

### Chat (Text Only)
```
POST /chat
Content-Type: application/json

{"text": "Hello, how are you?"}
```
Returns: `{"response": "I'm doing well, thanks for asking!"}`

### Text-to-Speech
```
POST /tts
Content-Type: application/json

{"text": "Hello, how are you?"}
```
Returns: MP3 audio data

### WebSocket
```
WS /ws
```

**Client sends** (JSON):
```json
{"text": "Hello, how are you?"}
```

**Server responds** with binary audio data (MP3) or an error:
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
    async with websockets.connect("ws://localhost:8000/ws") as ws:
        await ws.send(json.dumps({"text": "Hello, how are you?"}))
        audio = await ws.recv()
        with open("response.mp3", "wb") as f:
            f.write(audio)
        print("Audio saved!")

asyncio.run(test_tts())
```

### cURL

```bash
# Chat endpoint
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello"}'

# TTS endpoint
curl -X POST http://localhost:8000/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello"}' \
  -o response.mp3
```

## Testing

```bash
pytest tests/ -v
```

## Deployment

### Railway

```bash
railway login
railway init
railway up
# Add OPENAI_API_KEY in Railway dashboard → Variables
```

## Architecture

```
Client → WebSocket → OpenAI LLM → OpenAI TTS → Audio Response
```

The service maintains conversation history per WebSocket connection, enabling multi-turn conversations with context awareness.

## Error Handling

- **Missing API Key**: Returns clear error message, app still runs
- **Invalid JSON**: Returns error, connection stays open
- **API errors**: Logged and returned as user-friendly messages
- **Timeouts**: Configurable with clear error response

## License

MIT
