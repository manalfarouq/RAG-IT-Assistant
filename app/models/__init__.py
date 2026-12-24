"""Importing the models registers them in Base.metadata."""
from .query_model import Query
from .user_model import User

__all__ = ["Query", "User"]
