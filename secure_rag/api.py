# Build the API

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from secure_rag.retrieval import search_documents

app = FastAPI(
    title="Row-Level Secure RAG Engine",
    description="A retrieval engine with document-level authorization"
)


class SearchRequest(BaseModel):
    user_id: str
    query: str


@app.post("/search")
def search(request: SearchRequest):
    results = search_documents(
        request.user_id,
        request.query
    )

    return {
        "results": results
    }