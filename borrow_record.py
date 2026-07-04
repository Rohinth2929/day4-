"""
BorrowRecord model -- one row per borrow transaction.

A returned book keeps its row (return_date gets filled in, status flips to
`returned`) instead of being deleted, so "borrow history" in Phase 2 is just
a filtered query on this table rather than a separate audit log.
"""

import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, Numeric
from sqlalchemy import func as sql_func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.book import Book
    from app.models.user import User


class BorrowStatus(str, enum.Enum):
    borrowed = "borrowed"
    returned = "returned"
    overdue = "overdue"


class BorrowRecord(Base):
    __tablename__ = "borrow_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), index=True, nullable=False)

    borrow_date: Mapped[datetime] = mapped_column(DateTime, server_default=sql_func.now())
    due_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    return_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    status: Mapped[BorrowStatus] = mapped_column(
        Enum(BorrowStatus), default=BorrowStatus.borrowed, index=True, nullable=False
    )
    renew_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    fine_amount: Mapped[float] = mapped_column(Numeric(6, 2), default=0)
    fine_paid: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=sql_func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=sql_func.now(), onupdate=sql_func.now()
    )

    user: Mapped["User"] = relationship(back_populates="borrow_records")
    book: Mapped["Book"] = relationship(back_populates="borrow_records")

    def __repr__(self) -> str:
        return f"<BorrowRecord id={self.id} user_id={self.user_id} book_id={self.book_id} status={self.status.value}>"
