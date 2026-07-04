"""
Importing this package registers every model on Base.metadata.

Alembic's autogenerate and `Base.metadata.create_all()` both only know about
models that have actually been imported somewhere -- so app/database.py's
Base wouldn't "see" e.g. Book unless something imports app.models.book. This
file is that "something": alembic/env.py and the test suite both just do
`from app.models import *` (or import this package) instead of listing
every model module individually.
"""

from app.models.admin import Admin
from app.models.author import Author
from app.models.book import Book
from app.models.borrow_record import BorrowRecord, BorrowStatus
from app.models.category import Category
from app.models.chat_history import ChatHistory, ChatRole
from app.models.recommendation import Recommendation
from app.models.user import User, UserRole

__all__ = [
    "Admin",
    "Author",
    "Book",
    "BorrowRecord",
    "BorrowStatus",
    "Category",
    "ChatHistory",
    "ChatRole",
    "Recommendation",
    "User",
    "UserRole",
]
