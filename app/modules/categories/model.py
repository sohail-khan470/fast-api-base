import uuid
from sqlalchemy import Column, String, Text, Boolean, TIMESTAMP, text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base

from app.core.database import Base


class Category(Base):
    __tablename__ = "categories"

    category_id = Column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    category_name = Column(String(100), nullable=False)

    ssyk_code = Column(String(10), nullable=True)

    description = Column(Text, nullable=True)

    icon_name = Column(String(50), nullable=True)

    is_active = Column(Boolean, nullable=True, server_default=text("true"))

    created_at = Column(
        TIMESTAMP(timezone=True),
        nullable=True,
        server_default=func.now(),
    )

    updated_at = Column(
        TIMESTAMP(timezone=True),
        nullable=True,
        server_default=func.now(),
        onupdate=func.now(),
    )
