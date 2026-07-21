from fastapi import APIRouter
from schemas.chat import ChatRequest, ChatResponse
from services.geminiClient import ask_llm

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest):
    answer = ask_llm(request.message)
    print(answer)
    return {
        "response": answer
    }