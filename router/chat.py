import json
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage, AIMessage

from services.geminiClient import llm

router = APIRouter(prefix="/chat", tags=["chat"])


def _build_messages(prompt: str, history_json: str) -> list:
    """
    Converts JSON history into proper LangChain message objects,
    so the model gets real conversational structure instead of a flat string.
    """
    try:
        print(history_json)
        history: list[dict] = json.loads(history_json) if history_json else []
    except json.JSONDecodeError:
        history = []
    print(history)
    messages = []
    for turn in history:
        role = turn.get("role", "user")
        content = turn.get("content", "")
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))

    messages.append(HumanMessage(content=prompt))
    return messages


def _stream_llm_response(prompt: str, history_json: str):
    messages = _build_messages(prompt, history_json)
    print(messages)
    try:
        for chunk in llm.stream(messages):
            if chunk.text:
                payload = json.dumps({"text": chunk.text, "done": False})
                yield f"data: {payload}\n\n"
    except Exception as exc:
        error_payload = json.dumps({"text": f"[error: {exc}]", "done": True})
        yield f"data: {error_payload}\n\n"
        return

    final_payload = json.dumps({"text": "", "done": True})
    yield f"data: {final_payload}\n\n"


@router.get("/stream")
def chat_stream(
    prompt: str = Query(..., min_length=1),
    history: str = Query(default=""),
):
    return StreamingResponse(
        _stream_llm_response(prompt, history),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )