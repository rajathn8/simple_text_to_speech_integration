"""Text-to-Speech WebSocket Service - Rajath Rao for Engineered Arts"""

import json
import logging
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import Response, FileResponse
from pydantic import BaseModel, Field

from src.config import get_settings
from src.services import OpenAIService, ServiceError

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

service: OpenAIService = None


class TextMessage(BaseModel):
    text: str = Field(..., min_length=1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global service
    logger.info("Starting up...")
    service = OpenAIService(get_settings())
    logger.info("Ready")
    yield


app = FastAPI(
    title="Text-to-Speech WebSocket Service",
    description="""**Rajath Rao** | [LinkedIn](https://www.linkedin.com/in/rajathn8/) | +44 7415 474312

---
Client → WebSocket → OpenAI LLM → OpenAI TTS → Audio Response

**[Open Demo](/ws-test)** | [API Docs](/docs)""",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "api_key_configured": bool(service and service.api_key),
    }


@app.get("/ws-test")
async def demo():
    """Interactive WebSocket demo page."""
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.post("/chat")
async def chat(msg: TextMessage):
    """LLM chat endpoint (text only)."""
    try:
        return {"response": await service.chat(msg.text, [])}
    except ServiceError as e:
        return {"error": str(e)}


@app.post(
    "/tts", response_class=Response, responses={200: {"content": {"audio/mpeg": {}}}}
)
async def tts(msg: TextMessage):
    """Full text-to-speech pipeline. Returns MP3 audio."""
    try:
        text = await service.chat(msg.text, [])
        audio = await service.synthesize(text)
        return Response(content=audio, media_type="audio/mpeg")
    except ServiceError as e:
        return Response(content=str(e), status_code=500)


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    """WebSocket endpoint: send {"text": "..."}, receive MP3 audio."""
    await ws.accept()
    history = []
    logger.info("WebSocket connected")

    try:
        while True:
            data = await ws.receive_text()
            try:
                msg = TextMessage(**json.loads(data))
            except Exception:
                await ws.send_json({"error": "Invalid message format"})
                continue

            try:
                response = await service.chat(msg.text, history)
                history.extend(
                    [
                        {"role": "user", "content": msg.text},
                        {"role": "assistant", "content": response},
                    ]
                )
                audio = await service.synthesize(response)
                await ws.send_bytes(audio)
            except ServiceError as e:
                await ws.send_json({"error": str(e)})

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
