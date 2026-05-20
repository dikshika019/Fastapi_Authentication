from sqlalchemy import Column, Integer, String
from database import Base

# This class defines the structure of your MySQL table
class UserDB(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    experience = Column(String(50), nullable=False)  # Stores 'student', 'working', or 'other'
    email = Column(String(150), unique=True, index=True, nullable=False)
    contact = Column(String(20), nullable=False)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)