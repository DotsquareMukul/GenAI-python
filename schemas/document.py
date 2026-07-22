from pydantic import BaseModel
from typing import Optional, Dict


class DocumentRequest(BaseModel):
    content: str
    metadata: Optional[Dict[str, str]] = {}

class QueryRequest(BaseModel):
    query: str 
    source:Optional[str]
    

    
class DocumentMetadataItem(BaseModel):
    source: str
    type: str | None = None
    video_id: str | None = None


class DocumentMetadataResponse(BaseModel):
    success: bool
    count: int
    metadata: list[DocumentMetadataItem]
   