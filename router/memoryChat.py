from fastapi import APIRouter, FastAPI
from fastapi.responses import StreamingResponse

from schemas.memoryChat import ChatRequest, HistoryResponse, ThreadListResponse
from services.chat_service import chat_service

router = APIRouter(prefix="/lang", tags=["chat"])



@router.post("/stream")
async def chat_stream(req: ChatRequest):
    return StreamingResponse(
        chat_service.stream_chat(req.message, req.thread_id),
        media_type="text/event-stream",
    )


@router.get("/history/{thread_id}", response_model=HistoryResponse)
async def get_history(thread_id: str):
    messages = await chat_service.get_history(thread_id)
    return {"messages": messages}


@router.get("/threads", response_model=ThreadListResponse)
async def list_threads():
    threads = await chat_service.list_threads()
    return {"threads": threads}