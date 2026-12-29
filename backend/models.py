
from sqlalchemy import Column, Integer, String, ForeignKey
from backend.database import Base


# Users table
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)


# Investigation cases table
class InvestigationCase(Base):
    __tablename__ = "investigation_cases"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    description = Column(String(500), nullable=False)
    severity = Column(String(20), nullable=False)

    assigned_to = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )
