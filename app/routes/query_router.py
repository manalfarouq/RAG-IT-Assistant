"""RAG query endpoint"""
import time
from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..auth.token_auth import get_current_user
from ..db.database import get_db
from ..models.query_model import Query
from ..models.user_model import User
from ..rag.pipeline import RAGPipeline
from ..schemas.query_schema import QueryRequest, QueryResponse

router = APIRouter(prefix="/query", tags=["RAG Query"])


@lru_cache
def get_pipeline() -> RAGPipeline:
    """Shared pipeline, created on first use rather than at import time."""
    return RAGPipeline()


@router.post("/", response_model=QueryResponse)
def query_rag(
    request: QueryRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    rag_pipeline: RAGPipeline = Depends(get_pipeline),
):
    """Answer a question from the handbook, and keep it in the user's history."""
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Question cannot be empty")

    start = time.perf_counter()
    answer, category = rag_pipeline.query(question)
    query = Query(
        user_id=user.id,
        question=question,
        answer=answer,
        cluster=category,
        latency_ms=round((time.perf_counter() - start) * 1000, 2),
    )
    db.add(query)
    db.commit()
    db.refresh(query)
    return query
