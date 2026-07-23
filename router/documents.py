from fastapi import APIRouter, HTTPException
from langchain_core.documents import Document

from schemas.document import DocumentRequest,QueryRequest
from services.vector_service import vector_db,text_splitter
from services.geminiClient import ask_llm

from schemas.document import DocumentMetadataResponse

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


# @router.get("/embeddings")
# def test_embeddings():
#     texts = [
#         "Today is Monday",
#         "Today is Tuesday",
#         "Today is April Fools day",
#     ]

#     vectors = embeddings.embed_documents(texts)

#     return {
#         "documents": len(vectors),
#         "embedding_dimension": len(vectors[0]),
#         "first_vector_preview": vectors[0][:10]  # First 10 values
#     }

@router.post("")
def add_document(request: DocumentRequest):
    doc = Document(
        page_content=request.content,
        metadata=request.metadata
    )
    chunks = text_splitter.split_documents([doc])

    
    try:
        print(chunks)
        ids = vector_db.add_documents(documents=chunks)
        print(ids)
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail=f"Failed to add document: {e}")

    return {
        "message": "Document added successfully",
        "chunks_added": len(ids),
        "ids": ids
    }

@router.post("/query")
def query_documents(request: QueryRequest):
    try:
        print(request.query)
        similar_docs = vector_db.similarity_search(request.query,k=3,filter={
            "source":request.source
        })
        if not similar_docs:
            return {
                "answer": "No relevant documents found.",
                "sources": []
            }

        context = "\n\n".join(doc.page_content for doc in similar_docs)
        print(context) 
        prompt = f"""Answer the question using only the context below.
If the context doesn't contain the answer, say you don't know.

Context:
{context}

Question: {request.query}

Answer:"""

        response = ask_llm(prompt)

        return {
            "answer": response,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {e}")
    

# @router.get("/metadata")
# def get_document_metadata():
#     results = vector_db.get(include=["metadatas"])
#     print(results)
#     unique = {}
#     for meta in results["metadatas"]:
#         key =  meta.get("source")
#         unique[key] = meta


@router.get("/metadata")
def get_document_metadata():
    try:
        results = vector_db.get(include=["metadatas"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch metadata: {e}")

    unique: dict[str, dict] = {}
    for meta in results.get("metadatas", []):
        if not meta:  # skips both None and empty dict {}
            continue
        source = meta.get("source")
        if not source:
            continue
        unique[source] = meta

    sorted_metadata = sorted(unique.values(), key=lambda m: m["source"].lower())

    return {
        "success": True,
        "count": len(sorted_metadata),
        "metadata": sorted_metadata,
    }