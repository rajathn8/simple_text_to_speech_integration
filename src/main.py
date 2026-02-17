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


@app.post("/chat")
async def chat(msg: TextMessage):
    try:
        return {"response": await service.chat(msg.text, [])}
    except ServiceError as e:
        return {"error": str(e)}


@app.get("/ws-test")
async def demo():
    return FileResponse(Path(__file__).parent / "static" / "index.html")

@app.post(
    "/tts", response_class=Response, responses={200: {"content": {"audio/mpeg": {}}}}
)
async def tts(msg: TextMessage):
    try:
        text = await service.chat(msg.text, [])
        audio = await service.synthesize(text)
        return Response(content=audio, media_type="audio/mpeg")
    except ServiceError as e:
        return Response(content=str(e), status_code=500)


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    """WebSocket handler: receive JSON messages and return MP3 audio blobs.

    Protocol (simple): client sends a JSON message: {"text": "..."}
    Server responds with binary MP3 audio for the LLM reply.

    Important details:
    - `history` is a simple Python list kept in memory per WebSocket
      connection. Multi-turn context is preserved only while the connection is
      open. If the client disconnects, the history is lost.
    - We validate incoming JSON to ensure it matches TextMessage. If invalid,
      the server returns a small JSON error and keeps the connection open.
    - The loop lets unexpected exceptions bubble to the ASGI server so they
      become visible in logs during development. In production you may want to
      catch/log and send structured errors back to clients instead.
    """
    # Accept the WebSocket connection (handshake).
    await ws.accept()
    history = []
    logger.info("WebSocket connected")

    try:
        while True:
            # Wait for a JSON text frame from the client.
            data = await ws.receive_text() # Incoming TEXT

            # Validate incoming JSON and message shape.
            try:
                msg = TextMessage(**json.loads(data))
            except Exception:
                # Send back an error JSON but keep the connection open.
                await ws.send_json({"error": "Invalid message format"})
                continue

            # Call the LLM with the current conversation history.
            # The service.chat() method is responsible for timeouts and raising
            # ServiceError on problems (API errors, missing key, timeouts).
            response = await service.chat(msg.text, history)

            # Append both the user and assistant messages to the in-memory history
            # so subsequent turns include past context.
            history.extend(
                [
                    {"role": "user", "content": msg.text},
                    {"role": "assistant", "content": response},
                ]
            )

            # Convert the assistant text to speech and send the raw audio bytes
            # back to the client as a binary WebSocket frame.
            audio = await service.synthesize(response)
            await ws.send_bytes(audio)

    except WebSocketDisconnect:
        # Client disconnected gracefully.
        logger.info("WebSocket disconnected")

    # Note: any unexpected exception will propagate to the ASGI server and be
    # visible in logs. In production you may wrap the loop with try/except and
    # send structured errors back to the client while logging the full stack.
