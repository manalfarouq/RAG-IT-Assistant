"""Routes d'administration"""
import logging

from fastapi import APIRouter, Depends, HTTPException

from ..auth.token_auth import require_admin
from ..scripts.init_vector_store import main as init_vector_store

router = APIRouter(prefix="/admin", tags=["Admin"])
logger = logging.getLogger(__name__)

@router.post("/reindex", dependencies=[Depends(require_admin)])
def reindex_vector_store():
    """Réindexe le vector store"""
    try:
        logger.info("🔄 Réindexation du vector store...")
        init_vector_store()
        return {
            "status": "success",
            "message": "Vector store réindexé."
        }
    except Exception as e:
        logger.error(f"❌ Erreur lors de la réindexation : {e}")
        raise HTTPException(status_code=500, detail="La réindexation a échoué") from e

@router.get("/health")
def admin_health():
    """Sanity check"""
    return {"status": "ok", "service": "admin"}
