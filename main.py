from fastapi import FastAPI
from fastapi import FastAPI
from database import engine
from models import Base
from router.chat import router as chat_router
from router.customer import router as customer_router
from router.documents import router as documents_router
from router.pdfuploader import router as pdf_router
from router.youtube import router as youtube_transcript

Base.metadata.create_all(bind=engine)

app=FastAPI()
app.include_router(customer_router)
app.include_router(chat_router)
app.include_router(pdf_router)
app.include_router(documents_router)
app.include_router(youtube_transcript)