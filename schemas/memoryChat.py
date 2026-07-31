from pydantic import BaseModel

class ChatRequest(BaseModel):
    message: str
    thread_id: str

class ChatMessage(BaseModel):
    role: str
    content: str

class HistoryResponse(BaseModel):
    messages: list[ChatMessage]

class ThreadListResponse(BaseModel):
    threads: list[str]    