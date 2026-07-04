"""
Book model.

`total_copies` / `available_copies` is a simple, fast way to answer "can this
be borrowed right now" without scanning borrow_records on every request --
the borrowing endpoints (Phase 2) increment/decrement `available_copies`
inside the same transaction that creates/closes a borrow record, so the two
never drift apart.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy import func as sql_func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.author import Author
    from app.models.borrow_record import BorrowRecord
    from app.models.category import Category
    from app.models.recommendation import Recommendation


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    isbn: Mapped[Optional[str]] = mapped_column(String(20), unique=True, index=True, nullable=True)

    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"), index=True, nullable=False)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), index=True, nullable=False)

    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    publisher: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    publication_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    language: Mapped[Optional[str]] = mapped_column(String(50), default="English")
    page_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    cover_image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    pdf_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    total_copies: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    available_copies: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=sql_func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=sql_func.now(), onupdate=sql_func.now()
    )

    # --- relationships ---------------------------------------------------
    author: Mapped["Author"] = relationship(back_populates="books")
    category: Mapped["Category"] = relationship(back_populates="books")
    borrow_records: Mapped[list["BorrowRecord"]] = relationship(back_populates="book")
    recommendations: Mapped[list["Recommendation"]] = relationship(back_populates="book")

    @property
    def is_available(self) -> bool:
        return self.available_copies > 0

    def __repr__(self) -> str:
        return f"<Book id={self.id} title={self.title!r}>"
