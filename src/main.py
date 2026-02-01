import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket
from fastapi.responses import Response, HTMLResponse

from src.websocket_handler import WebSocketHandler
from src.models.schemas import TextMessage
from src.services.llm_service import LLMServiceError
from src.services.tts_service import TTSServiceError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

# Global handler instance
websocket_handler: WebSocketHandler | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup/shutdown events."""
    global websocket_handler

    logger.info("Starting up application...")
    websocket_handler = WebSocketHandler()
    logger.info("Application started successfully")

    yield

    logger.info("Shutting down application...")


app = FastAPI(
    title="Text-to-Speech WebSocket Service",
    description="""
**Rajath Rao** | Full Stack Developer Assignment for **Engineered Arts**

[LinkedIn](https://www.linkedin.com/in/rajathn8/) | +44 7415 474312

---

## Architecture

Client &rarr; WebSocket &rarr; FastAPI &rarr; OpenAI LLM &rarr; OpenAI TTS &rarr; Audio Response

## Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/chat` | POST | LLM chat (text response) |
| `/tts` | POST | Full pipeline (MP3 audio) |
| `/ws-test` | GET | Interactive demo page |
| `/ws` | WebSocket | Real-time text-to-speech |

## WebSocket Usage

```json
{"text": "Hello, how are you?"}
```

Returns binary MP3 audio data.

---

**[Open Interactive Demo](/ws-test)**
""",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/ws-test", response_class=HTMLResponse, include_in_schema=True)
async def websocket_test_page():
    """
    Interactive WebSocket test page.

    Open this in your browser to test the WebSocket endpoint with a simple UI.
    """
    return """
<!DOCTYPE html>
<html>
<head>
    <title>Text-to-Speech WebSocket Service | Rajath Rao</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #0f0f23 0%, #1a1a3e 50%, #0f0f23 100%);
            color: #eee;
            min-height: 100vh;
        }
        .header {
            background: linear-gradient(90deg, #00d4aa 0%, #00a8cc 100%);
            padding: 30px 40px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 20px;
        }
        .header-left h1 {
            font-size: 28px;
            color: #0f0f23;
            margin-bottom: 5px;
        }
        .header-left .subtitle {
            font-size: 16px;
            color: #1a1a3e;
            font-weight: 500;
        }
        .header-right {
            text-align: right;
        }
        .header-right .name {
            font-size: 22px;
            font-weight: 700;
            color: #0f0f23;
        }
        .header-right .company {
            font-size: 14px;
            color: #1a1a3e;
            margin-bottom: 8px;
        }
        .contact-links {
            display: flex;
            gap: 15px;
            justify-content: flex-end;
        }
        .contact-links a {
            color: #0f0f23;
            text-decoration: none;
            font-size: 13px;
            font-weight: 500;
            padding: 5px 12px;
            background: rgba(255,255,255,0.3);
            border-radius: 20px;
            transition: all 0.2s;
        }
        .contact-links a:hover {
            background: rgba(255,255,255,0.5);
        }
        .container {
            max-width: 900px;
            margin: 0 auto;
            padding: 30px 20px;
        }
        .card {
            background: rgba(22, 33, 62, 0.8);
            border: 1px solid rgba(0, 212, 170, 0.2);
            border-radius: 12px;
            padding: 25px;
            margin-bottom: 20px;
            backdrop-filter: blur(10px);
        }
        .card-title {
            color: #00d4aa;
            font-size: 18px;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .status {
            padding: 12px 20px;
            border-radius: 8px;
            font-weight: 600;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }
        .status::before {
            content: '';
            width: 10px;
            height: 10px;
            border-radius: 50%;
        }
        .connected {
            background: rgba(27, 67, 50, 0.8);
            color: #95d5b2;
        }
        .connected::before { background: #95d5b2; }
        .disconnected {
            background: rgba(92, 26, 26, 0.8);
            color: #f8a0a0;
        }
        .disconnected::before { background: #f8a0a0; }
        .btn-group {
            display: flex;
            gap: 10px;
            margin: 15px 0;
            flex-wrap: wrap;
        }
        input[type="text"] {
            width: 100%;
            padding: 16px 20px;
            font-size: 16px;
            border: 2px solid rgba(0, 212, 170, 0.3);
            border-radius: 10px;
            background: rgba(15, 15, 35, 0.8);
            color: #eee;
            transition: all 0.2s;
        }
        input[type="text"]:focus {
            outline: none;
            border-color: #00d4aa;
            box-shadow: 0 0 20px rgba(0, 212, 170, 0.2);
        }
        input[type="text"]::placeholder {
            color: #666;
        }
        button {
            padding: 14px 28px;
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
            border: none;
            border-radius: 8px;
            transition: all 0.2s;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }
        .btn-primary {
            background: linear-gradient(90deg, #00d4aa 0%, #00a8cc 100%);
            color: #0f0f23;
        }
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(0, 212, 170, 0.4);
        }
        .btn-secondary {
            background: rgba(51, 51, 51, 0.8);
            color: #eee;
            border: 1px solid #444;
        }
        .btn-secondary:hover {
            background: rgba(68, 68, 68, 0.8);
        }
        .btn-danger {
            background: linear-gradient(90deg, #c9184a 0%, #ff4d6d 100%);
            color: #fff;
        }
        .btn-danger:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(201, 24, 74, 0.4);
        }
        #messages {
            border: 1px solid rgba(0, 212, 170, 0.2);
            border-radius: 10px;
            padding: 15px;
            height: 220px;
            overflow-y: auto;
            background: rgba(15, 15, 35, 0.6);
        }
        .message {
            padding: 10px 14px;
            margin: 6px 0;
            border-radius: 8px;
            font-size: 14px;
        }
        .sent {
            background: rgba(15, 52, 96, 0.8);
            border-left: 3px solid #00a8cc;
        }
        .received {
            background: rgba(27, 67, 50, 0.8);
            border-left: 3px solid #00d4aa;
        }
        .error {
            background: rgba(92, 26, 26, 0.8);
            color: #f8a0a0;
            border-left: 3px solid #c9184a;
        }
        .audio-container {
            background: rgba(15, 15, 35, 0.6);
            padding: 20px;
            border-radius: 10px;
            border: 1px solid rgba(0, 212, 170, 0.2);
        }
        .audio-container label {
            display: block;
            margin-bottom: 12px;
            color: #00d4aa;
            font-weight: 600;
        }
        audio {
            width: 100%;
            border-radius: 8px;
        }
        .tech-stack {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin-top: 10px;
        }
        .tech-badge {
            background: rgba(0, 212, 170, 0.15);
            color: #00d4aa;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 500;
            border: 1px solid rgba(0, 212, 170, 0.3);
        }
        .flow-diagram {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            padding: 20px;
            flex-wrap: wrap;
        }
        .flow-step {
            background: rgba(0, 212, 170, 0.1);
            border: 1px solid rgba(0, 212, 170, 0.3);
            padding: 12px 18px;
            border-radius: 8px;
            font-size: 14px;
            text-align: center;
        }
        .flow-arrow {
            color: #00d4aa;
            font-size: 20px;
        }
        .footer {
            text-align: center;
            padding: 30px;
            color: #666;
            font-size: 13px;
        }
        .footer a {
            color: #00d4aa;
            text-decoration: none;
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="header-left">
            <h1>Text-to-Speech WebSocket Service</h1>
            <div class="subtitle">Full Stack Developer Take-Home Assignment</div>
        </div>
        <div class="header-right">
            <div class="name">Rajath Rao</div>
            <div class="company">Presentation for Engineered Arts</div>
            <div class="contact-links">
                <a href="https://www.linkedin.com/in/rajathn8/" target="_blank">LinkedIn</a>
                <a href="tel:+447415474312">+44 7415 474312</a>
            </div>
        </div>
    </div>

    <div class="container">
        <div class="card">
            <div class="card-title">Architecture Overview</div>
            <div class="flow-diagram">
                <div class="flow-step">Client<br><small>WebSocket</small></div>
                <div class="flow-arrow">&rarr;</div>
                <div class="flow-step">FastAPI<br><small>Python/asyncio</small></div>
                <div class="flow-arrow">&rarr;</div>
                <div class="flow-step">OpenAI LLM<br><small>GPT-4o-mini</small></div>
                <div class="flow-arrow">&rarr;</div>
                <div class="flow-step">OpenAI TTS<br><small>Text-to-Speech</small></div>
                <div class="flow-arrow">&rarr;</div>
                <div class="flow-step">Audio<br><small>MP3 Response</small></div>
            </div>
            <div class="tech-stack">
                <span class="tech-badge">Python 3.13</span>
                <span class="tech-badge">FastAPI</span>
                <span class="tech-badge">WebSockets</span>
                <span class="tech-badge">asyncio</span>
                <span class="tech-badge">OpenAI API</span>
                <span class="tech-badge">Pydantic</span>
                <span class="tech-badge">pytest</span>
            </div>
        </div>

        <div class="card">
            <div class="card-title">Live Demo - WebSocket Connection</div>
            <div id="status" class="status disconnected">Disconnected</div>
            <div class="btn-group">
                <button onclick="connect()" class="btn-primary">Connect WebSocket</button>
                <button onclick="disconnect()" class="btn-danger">Disconnect</button>
            </div>
        </div>

        <div class="card">
            <div class="card-title">Send a Message</div>
            <input type="text" id="messageInput" placeholder="Type your message and press Enter..." onkeypress="if(event.key==='Enter')sendMessage()">
            <div class="btn-group">
                <button onclick="sendMessage()" class="btn-primary">Send Message</button>
                <button onclick="clearMessages()" class="btn-secondary">Clear Log</button>
            </div>
        </div>

        <div class="card">
            <div class="card-title">Message Log</div>
            <div id="messages"></div>
        </div>

        <div class="card">
            <div class="card-title">Audio Response</div>
            <div class="audio-container">
                <label>Latest synthesized speech from OpenAI TTS:</label>
                <audio id="audioPlayer" controls></audio>
            </div>
        </div>
    </div>

    <div class="footer">
        Built by <a href="https://www.linkedin.com/in/rajathn8/" target="_blank">Rajath Rao</a> |
        <a href="/docs">API Documentation</a> |
        <a href="https://github.com/rajathn8/" target="_blank">GitHub</a>
    </div>

    <script>
        let ws = null;
        const statusEl = document.getElementById('status');
        const messagesEl = document.getElementById('messages');
        const audioPlayer = document.getElementById('audioPlayer');

        function log(text, className = '') {
            const div = document.createElement('div');
            div.className = 'message ' + className;
            div.textContent = new Date().toLocaleTimeString() + ' - ' + text;
            messagesEl.appendChild(div);
            messagesEl.scrollTop = messagesEl.scrollHeight;
        }

        function connect() {
            if (ws) ws.close();

            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const wsUrl = protocol + '//' + window.location.host + '/ws';

            log('Connecting to ' + wsUrl + '...');
            ws = new WebSocket(wsUrl);

            ws.onopen = () => {
                statusEl.textContent = 'Connected';
                statusEl.className = 'status connected';
                log('WebSocket connected successfully!', 'received');
            };

            ws.onclose = () => {
                statusEl.textContent = 'Disconnected';
                statusEl.className = 'status disconnected';
                log('WebSocket disconnected', 'error');
                ws = null;
            };

            ws.onerror = (err) => {
                log('WebSocket error occurred', 'error');
            };

            ws.onmessage = async (event) => {
                if (event.data instanceof Blob) {
                    log('Received audio response (' + (event.data.size / 1024).toFixed(1) + ' KB)', 'received');
                    const audioUrl = URL.createObjectURL(event.data);
                    audioPlayer.src = audioUrl;
                    audioPlayer.play();
                } else {
                    const data = JSON.parse(event.data);
                    if (data.error) {
                        log('Error: ' + data.error, 'error');
                    } else {
                        log('Received: ' + event.data, 'received');
                    }
                }
            };
        }

        function disconnect() {
            if (ws) {
                ws.close();
                ws = null;
            }
        }

        function sendMessage() {
            const input = document.getElementById('messageInput');
            const text = input.value.trim();
            if (!text) return;
            if (!ws || ws.readyState !== WebSocket.OPEN) {
                log('Not connected! Click "Connect WebSocket" first.', 'error');
                return;
            }

            const message = JSON.stringify({ text: text });
            ws.send(message);
            log('Sent: ' + text, 'sent');
            input.value = '';
        }

        function clearMessages() {
            messagesEl.innerHTML = '';
        }

        // Auto-connect on page load
        connect();
    </script>
</body>
</html>
"""


@app.post("/chat")
async def chat(message: TextMessage):
    """
    HTTP endpoint for LLM chat (text only, no audio).

    Useful for testing the LLM integration separately.
    """
    try:
        llm_response = await websocket_handler.llm_service.get_completion(
            message.text, []
        )
        return {"response": llm_response}
    except LLMServiceError as e:
        return {"error": str(e)}


@app.post(
    "/tts",
    response_class=Response,
    responses={
        200: {
            "content": {"audio/mpeg": {}},
            "description": "Audio file (MP3) of the LLM response",
        }
    },
)
async def text_to_speech(message: TextMessage):
    """
    HTTP endpoint for text-to-speech processing.

    Sends text to OpenAI LLM, then converts the response to speech.
    Returns MP3 audio data.
    """
    try:
        # Get LLM response
        llm_response = await websocket_handler.llm_service.get_completion(
            message.text, []
        )

        # Convert to speech
        audio_data = await websocket_handler.tts_service.synthesize(llm_response)

        return Response(
            content=audio_data,
            media_type="audio/mpeg",
            headers={"Content-Disposition": "attachment; filename=response.mp3"},
        )

    except LLMServiceError as e:
        return Response(content=str(e), status_code=500)
    except TTSServiceError as e:
        return Response(content=str(e), status_code=500)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for text-to-speech processing.

    Accepts JSON messages with format: {"text": "your message here"}
    Returns binary audio data (MP3 format) or JSON error messages.
    """
    await websocket_handler.handle_connection(websocket)
