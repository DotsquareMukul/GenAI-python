# routes/chat.py
import json
import logging
import uuid
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, ValidationError
from langchain_core.messages import AIMessageChunk

from services.agent import agent

router = APIRouter(prefix="/agent", tags=["chat"])

logger = logging.getLogger("agent.chat")


class ChatMessage(BaseModel):
    prompt: str


@router.websocket("/ws")
async def agent_chat_websocket(websocket: WebSocket):
    await websocket.accept()
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    logger.info("WebSocket connected | thread_id=%s | client=%s", thread_id, websocket.client)

    try:
        while True:
            raw = await websocket.receive_text()
            logger.debug("Raw message received | thread_id=%s | raw=%s", thread_id, raw)

            try:
                data = ChatMessage.model_validate_json(raw)
            except ValidationError as e:
                logger.warning(
                    "Validation error | thread_id=%s | raw=%s | error=%s",
                    thread_id, raw, e,
                )
                await websocket.send_json({"error": str(e), "done": True})
                continue


            chunk_count = 0
            try:
                async for chunk, metadata in agent.astream(
                    {"messages": [{"role": "user", "content": data.prompt}]},
                    config=config,
                    stream_mode="messages",
                ):
                    # Only forward chunks from the model's own AI message,
                    # never tool call results or tool messages.
                    if not isinstance(chunk, AIMessageChunk):
                        continue

                    content = chunk.content
                    text = None

                    if isinstance(content, str):
                        text = content
                    elif isinstance(content, list):
                        # content can be a list of content blocks; pull text parts only
                        text = "".join(
                            block.get("text", "")
                            for block in content
                            if isinstance(block, dict) and block.get("type") == "text"
                        )

                    if text:
                        chunk_count += 1
                        await websocket.send_json({"text": text, "done": False})

              

            except Exception as exc:
              
                await websocket.send_json({"text": f"[error: {exc}]", "done": True})
                continue

            try:
                state_snapshot = agent.get_state(config).values
            except Exception:
                state_snapshot = {}

         

            await websocket.send_json({
                "text": "",
                "done": True,
                "selected_product": state_snapshot.get("selected_product"),
                "last_order_summary": state_snapshot.get("last_order_summary"),
            })

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected | thread_id=%s", thread_id)