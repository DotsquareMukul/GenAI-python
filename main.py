from fastapi import FastAPI
from fastapi import FastAPI
# from database import engine
# from models import Base
from fastapi.middleware.cors import CORSMiddleware
from router.chat import router as chat_router
# from router.customer import router as customer_router
from router.documents import router as documents_router
from router.pdfuploader import router as pdf_router
from router.youtube import router as youtube_transcript

# Base.metadata.create_all(bind=engine)



app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # which frontends can call this API
    allow_credentials=True,                     # allow cookies/auth headers
    allow_methods=["*"],                        # GET, POST, PUT, DELETE, etc.
    allow_headers=["*"],                        # Content-Type, Authorization, etc.
)

# app.include_router(customer_router)
app.include_router(chat_router)
app.include_router(pdf_router)
app.include_router(documents_router)
app.include_router(youtube_transcript)
