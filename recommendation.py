"""
Recommendation model -- stores the AI/rule-based engine's output (Phase 3)
so the frontend can just fetch "my recommendations" instead of recomputing
them on every page load, and so we can measure which recommendations
actually get borrowed later.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Float, ForeignKey, String
from sqlalchemy import func as sql_func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.book import Book
    from app.models.user import User


class Recommendation(Base):
    __tablename__ = "recommendations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), index=True, nullable=False)

    score: Mapped[float] = mapped_column(Float, default=0.0)
    reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=sql_func.now())

    user: Mapped["User"] = relationship(back_populates="recommendations")
    book: Mapped["Book"] = relationship(back_populates="recommendations")

    def __repr__(self) -> str:
        return f"<Recommendation user_id={self.user_id} book_id={self.book_id} score={self.score}>"
