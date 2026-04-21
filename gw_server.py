import logging
from typing import Any, Dict

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
import uvicorn


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("http-ws-server")

app = FastAPI(title="HTTP and WebSocket Server", version="1.0.0")


@app.get("/")
async def root() -> Dict[str, Any]:
    logger.info("HTTP GET / called")
    return {
        "message": "Server is running",
        "http": ["GET", "POST"],
        "websocket": "/ws",
        "port": 8765,
    }


@app.get("/health")
async def health() -> Dict[str, str]:
    logger.info("HTTP GET /health called")
    return {"status": "ok"}


@app.get("/health-check")
async def health_check() -> Dict[str, str]:
    logger.info("HTTP GET /health-check called")
    return {"status": "ok"}


@app.post("/api/commands")
async def echo(request: Request) -> JSONResponse:
    try:
        payload = await request.json()
    except Exception:
        payload = {"raw_body": (await request.body()).decode("utf-8", errors="replace")}

    logger.info("HTTP POST /api/commands called with payload: %s", payload)
    return JSONResponse(
        content={
            "message": "POST received",
            "received": "status is OK.",
        }
    )


@app.post("/echo")
async def echo(request: Request) -> JSONResponse:
    try:
        payload = await request.json()
    except Exception:
        payload = {"raw_body": (await request.body()).decode("utf-8", errors="replace")}

    logger.info("HTTP POST /echo called with payload: %s", payload)
    return JSONResponse(
        content={
            "message": "POST received",
            "received": payload,
        }
    )


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await websocket.accept()
    client = f"{websocket.client.host}:{websocket.client.port}" if websocket.client else "unknown"
    logger.info("WebSocket client connected: %s", client)

    await websocket.send_json(
        {
            "message": "WebSocket connection established",
            "supported_examples": ["PING", "send commands", "JSON payload"],
        }
    )

    try:
        while True:
            data = await websocket.receive_text()
            logger.info("WebSocket message received from %s: %s", client, data)

            normalized = data.strip().upper()
            if normalized == "PING":
                await websocket.send_text("PONG")
                logger.info("WebSocket response sent to %s: PONG", client)
            else:
                await websocket.send_json(
                    {
                        "message": "Command received",
                        "command": data,
                        "status": "ok",
                    }
                )
                logger.info("WebSocket JSON response sent to %s", client)

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected: %s", client)
    except Exception as exc:
        logger.exception("Unexpected WebSocket error: %s", exc)
        try:
            await websocket.close(code=1011)
        except Exception:
            pass


if __name__ == "__main__":
    logger.info("Starting server on 0.0.0.0:8765")
    uvicorn.run(app, host="0.0.0.0", port=8765)
