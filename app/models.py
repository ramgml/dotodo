from datetime import datetime

from sqlalchemy import String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class BaseModel(Base):
    __abstract__ = True

    created_at: Mapped[datetime] = mapped_column(
        default=datetime.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=func.utcnow(),
        onupdate=func.utcnow(),
    )


class Todo(BaseModel):
    __tablename__ = "todo"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    archived: Mapped[bool] = mapped_column(default=False)
