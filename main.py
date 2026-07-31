from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi import FastAPI
# from database import engine
# from models import Base
from fastapi.middleware.cors import CORSMiddleware
from router.chat import router as chat_router
from router.agenticChat import router as agent_chat
# from router.customer import router as customer_router
from router.documents import router as documents_router
from router.pdfuploader import router as pdf_router
from router.youtube import router as youtube_transcript
from router.memoryChat import router as memory_chat

# Base.metadata.create_all(bind=engine)

import logging

from services.chat_service import chat_service

logging.basicConfig(
    level=logging.INFO,  # use DEBUG locally if you want the raw payload logs
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await chat_service.start()
    yield
    await chat_service.stop()
app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # which frontends can call this API
    allow_credentials=True,                     # allow cookies/auth headers
    allow_methods=["*"],                        # GET, POST, PUT, DELETE, etc.
    allow_headers=["*"],                        # Content-Type, Authorization, etc.
)

# app.include_router(customer_router)
app.include_router(chat_router)
app.include_router(memory_chat)
app.include_router(pdf_router)
app.include_router(documents_router)
app.include_router(youtube_transcript)
app.include_router(agent_chat)
