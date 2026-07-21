from pydantic import BaseModel
from typing import Optional, Dict


class DocumentRequest(BaseModel):
    content: str
    metadata: Optional[Dict[str, str]] = {}

class QueryRequest(BaseModel):
    query: str 
    source:Optional[str]
    

    

   