"""
ChatHistory model -- one row per message (both the user's and the AI
librarian's replies), grouped by `session_id` so a conversation can be
reloaded when the user reopens the AI Chat page.
"""

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy import func as sql_func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class ChatRole(str, enum.Enum):
    user = "user"
    assistant = "assistant"


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    session_id: Mapped[str] = mapped_column(
        String(36), index=True, default=lambda: str(uuid.uuid4())
    )

    role: Mapped[ChatRole] = mapped_column(Enum(ChatRole), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=sql_func.now(), index=True)

    user: Mapped["User"] = relationship(back_populates="chat_messages")

    def __repr__(self) -> str:
        return f"<ChatHistory id={self.id} session_id={self.session_id} role={self.role.value}>"
