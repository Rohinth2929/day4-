"""
Admin model.

A one-row-per-admin extension of `users`, for data that only matters for
staff accounts (department, permission scope). A user only gets a row here
once they're promoted to role=admin -- see the admin-management endpoints
added in Phase 4.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy import func as sql_func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class Admin(Base):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    department: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    # Comma-separated scope for now (e.g. "books,users,reports") -- deliberately
    # simple. Swap for a proper permissions table if the app ever needs
    # per-admin granularity beyond "full admin access".
    permissions: Mapped[str] = mapped_column(String(255), default="full")

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=sql_func.now())

    user: Mapped["User"] = relationship(back_populates="admin_profile")

    def __repr__(self) -> str:
        return f"<Admin id={self.id} user_id={self.user_id}>"
