from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. Update this URL with your MySQL credentials:
# Format: mysql+pymysql://[user]:[password]@[host]:[port]/[database_name]
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:54321@localhost:3306/fastapi_auth"

# 2. Create the engine for MySQL
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 3. Create Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Base class for your database models
Base = declarative_base()

# 5. Dependency to get the database session (the function we discussed earlier)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()