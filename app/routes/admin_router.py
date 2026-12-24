"""Routes d'administration"""
from fastapi import APIRouter, Depends, HTTPException

from ..auth.token_auth import require_admin
from ..scripts.init_vector_store import main as init_vector_store

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.post("/reindex", dependencies=[Depends(require_admin)])
def reindex_vector_store():
    """Réindexe le vector store"""
    try:
        return {"status": "success", "indexed_chunks": init_vector_store()}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail="PDF du manuel introuvable (PDF_PATH)") from e
