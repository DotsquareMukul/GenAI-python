import json
import asyncio
import tempfile
import os
from fastapi import APIRouter, UploadFile, File, HTTPException
from google import genai
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import  ValidationError
from langchain_core.messages import HumanMessage, AIMessage,SystemMessage
from schemas.chat import ChatTurn,ChatMessage
from services.vector_service import vector_db

from services.geminiClient import llm
genai_client = genai.Client()

RELEVANCE_THRESHOLD = 0.75  # tune based on your embedding model/distance metric

router = APIRouter(prefix="/chat", tags=["chat"])

def _get_relevant_context(query: str, source: str | None = None) -> str | None:
    """
    Searches the vector store with scores and returns a joined context string
    only if results pass the relevance threshold. Returns None otherwise,
    so the chat can fall back to normal conversation.
    """
    search_kwargs = {"k": 3}
    if source:
        search_kwargs["filter"] = {"source": source}

    results = vector_db.similarity_search(query, k=3)
    if not results:
        return None

   

    return "\n\n".join(doc.page_content for doc in results)


def _build_messages(
    prompt: str,
    history: list[ChatTurn],
    file_id: Optional[str] = None,
    mime_type: Optional[str] = None,
) -> list:
    messages = []
    for turn in history:
        if turn.role == "user":
            messages.append(HumanMessage(content=turn.content))
        elif turn.role == "assistant":
            messages.append(AIMessage(content=turn.content))

    if file_id:
        content = [
            {"type": "text", "text": prompt},
            {"type": "file", "file_id": file_id, "mime_type": mime_type or "application/pdf"},
        ]
    else:
        content = prompt

    messages.append(HumanMessage(content=content))
    return messages


async def _upload_pdf_and_wait(path: str):
    myfile = await asyncio.to_thread(genai_client.files.upload, file=path)
    while myfile.state.name == "PROCESSING":
        await asyncio.sleep(2)
        myfile = await asyncio.to_thread(genai_client.files.get, name=myfile.name)
    if myfile.state.name == "FAILED":
        raise HTTPException(status_code=422, detail="PDF processing failed")
    return myfile



@router.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    suffix = os.path.splitext(file.filename)[1] or ".pdf"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        myfile = await _upload_pdf_and_wait(tmp_path)
        return {"file_id": myfile.uri, "mime_type": "application/pdf", "name": file.filename}
    finally:
        os.remove(tmp_path)


@router.websocket("/ws")
async def chat_websocket(websocket: WebSocket):
    await websocket.accept()
    server_history: list[ChatTurn] = []

    try:
        while True:
            raw = await websocket.receive_text()

            try:
                data = ChatMessage.model_validate_json(raw)
            except ValidationError as e:
                await websocket.send_json({"error": str(e), "done": True})
                continue

            history = data.history or server_history
            messages = _build_messages(data.prompt, history, data.file_id, data.mime_type)

            full_response = ""
            try:
                async for chunk in llm.astream(messages):
                    if chunk.text:
                        full_response += chunk.text
                        await websocket.send_json({"text": chunk.text, "done": False})
            except Exception as exc:
                await websocket.send_json({"text": f"[error: {exc}]", "done": True})
                continue

            await websocket.send_json({"text": "", "done": True})

            server_history.append(ChatTurn(role="user", content=data.prompt))
            server_history.append(ChatTurn(role="assistant", content=full_response))

    except WebSocketDisconnect:
        pass