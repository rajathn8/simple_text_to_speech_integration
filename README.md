# Text-to-Speech WebSocket Service

**Rajath Rao** | [LinkedIn](https://www.linkedin.com/in/rajathn8/) | +44 7415 474312

Real-time text-to-speech using OpenAI GPT + TTS via WebSocket.

---

## Features

- WebSocket streaming for real-time audio responses
- Multi-turn conversation with context memory
- REST endpoints for chat and TTS
- Interactive demo page
- Configurable models and voices

---

## Run Locally

```bash
# 1. Clone and enter directory
git clone https://github.com/rajathrao/simple_text_to_speech_integration.git
cd simple_text_to_speech_integration

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set your OpenAI API key
export OPENAI_API_KEY=your_key_here  # Windows: set OPENAI_API_KEY=your_key_here

# 5. Start server
uvicorn src.main:app --reload
```

Open http://localhost:8000/ws-test for the interactive demo.

---

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/ws-test` | Interactive demo |
| GET | `/docs` | API documentation |
| POST | `/chat` | Chat (text response) |
| POST | `/tts` | Chat + TTS (MP3 response) |
| WS | `/ws` | WebSocket (streaming audio) |

---

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | required | Your OpenAI API key |
| `LLM_MODEL` | gpt-4o-mini | Chat model |
| `LLM_MAX_TOKENS` | 500 | Max response tokens |
| `TTS_MODEL` | tts-1 | TTS model |
| `TTS_VOICE` | alloy | Voice (alloy, echo, fable, onyx, nova, shimmer) |

---

## Example Usage

**cURL:**
```bash
# Chat
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello!"}'

# TTS (saves MP3)
curl -X POST http://localhost:8000/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello!"}' -o response.mp3
```

**Python WebSocket:**
```python
import asyncio, websockets, json

async def main():
    async with websockets.connect("ws://localhost:8000/ws") as ws:
        await ws.send(json.dumps({"text": "Hello!"}))
        audio = await ws.recv()
        open("response.mp3", "wb").write(audio)

asyncio.run(main())
```

---

## Architecture

```
Client → WebSocket → OpenAI GPT → OpenAI TTS → MP3 Audio
```

---

## Project Structure

```
src/
├── main.py        # FastAPI app & endpoints
├── services.py    # OpenAI LLM & TTS service
├── config.py      # Settings management
└── static/
    └── index.html # Interactive demo
tests/
├── test_main.py
└── test_services.py
```

---

## Testing

```bash
pytest tests/ -v
```

---

## Deploy to Railway

```bash
railway login && railway init && railway up
```

Add `OPENAI_API_KEY` in Railway dashboard → Variables.

---

## License

MIT
