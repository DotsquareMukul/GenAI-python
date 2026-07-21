import os
import shutil
import tempfile
from fastapi import UploadFile, File
from fastapi import APIRouter, HTTPException
from langchain_community.document_loaders import PyPDFLoader

from services.vector_service import vector_db, text_splitter

router = APIRouter(
    prefix="/uploadpdf",
    tags=["PDF"]
)

@router.post("")
def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    # Save uploaded file to a temp location (PyPDFLoader needs a file path)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        loader = PyPDFLoader(tmp_path)
        pages = loader.load()

        # Tag each chunk with the original filename
        for page in pages:
            page.metadata["source"] = file.filename

        chunks = text_splitter.split_documents(pages)

        ids = vector_db.add_documents(chunks)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process PDF: {e}")

    finally:
        os.remove(tmp_path)  # clean up temp file

    return {
        "message": "PDF processed successfully",
        "filename": file.filename,
        "pages": len(pages),
        "chunks_added": len(ids)
    }