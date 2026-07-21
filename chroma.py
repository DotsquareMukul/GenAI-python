import os
import time
from dotenv import load_dotenv

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

print("1. Setting up embeddings...")
embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",  # Updated model name
    task_type="retrieval_document",                  # seconds
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    max_retries=2,
    request_timeout=10
)
print("Testing Google API call directly...")
try:
    vector = embeddings.embed_documents(["This is a test"])
    print("API Success! Vector length:", len(vector[0]))
except Exception as e:
    print("API Error:", e)
print("\n2. Creating Chroma client...")
start = time.time()

vector_db = Chroma(
    collection_name="example_collection",
    embedding_function=embeddings,
    persist_directory="./chroma_langchain_db",  # Where to save data locally, remove if not necessary
)
print(f"   Chroma client created in {time.time() - start:.2f}s")

print("3. Creating test document...")
doc = Document(page_content="This is a simple test document.", metadata={"source": "test"})

print("4. Adding document to Chroma...")
start = time.time()
ids = vector_db.add_documents(documents=[doc])
print(f"   Added in {time.time() - start:.2f}s, ids: {ids}")

print("5. Querying back...")
results = vector_db.similarity_search("test document", k=1)
print(f"   Got {len(results)} result(s): {results[0].page_content if results else 'NONE'}")

print("\nDONE — everything worked.")