from pydantic import BaseModel
from typing import Literal,Optional

class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str

class ChatMessage(BaseModel):
    prompt: str
    history: list[ChatTurn] = []
    file_id: Optional[str] = None       # comes from /chat/upload-pdf response
    mime_type: Optional[str] = "application/pdf"

    