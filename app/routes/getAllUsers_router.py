"""
Route pour récupérer les utilisateurs
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from ..auth.token_auth import require_admin
from ..db.database import get_db
from ..models.user_model import User
from ..schemas.user_schema import UserResponse


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=List[UserResponse], dependencies=[Depends(require_admin)])
def get_all_users(db: Session = Depends(get_db)):
    """
    Récupère tous les utilisateurs (administrateurs seulement)
    (Sans les mots de passe)
    """
    users = db.query(User).all()
    return users
