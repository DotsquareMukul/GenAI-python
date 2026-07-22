import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.7,
)
def ask_llm(prompt: str) -> str:
    try:
        response = llm.invoke(prompt)
        return response.text
    except Exception as exc:
        print(f"LLM call failed: {exc}")
        return "Sorry, I couldn't process that request."
   