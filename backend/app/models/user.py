"""User database model and roles."""

import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, Enum as SqlAlchemyEnum, DateTime

from app.database import Base

class UserRole(str, enum.Enum):
    """Roles for users within the system."""
    ADMIN = "Admin"
    REVIEWER = "Reviewer"
    VIEWER = "Viewer"

class User(Base):
    """Database table schema mapping to the 'users' table."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(SqlAlchemyEnum(UserRole), nullable=False, default=UserRole.VIEWER)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
