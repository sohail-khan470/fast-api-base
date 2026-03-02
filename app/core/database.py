# db.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import NullPool
from app.core.config import get_settings  # Import the function, not the class
from app.core.logging import logger

# Get DATABASE_URL - Don't use Settings.DATABASE_URL directly
try:
    # Call get_settings() to get an instance
    settings = get_settings()
    DATABASE_URL = settings.DATABASE_URL
    logger.info(f"Loaded database URL from settings")
except Exception as e:
    logger.error(f"Failed to load settings: {e}")
    DATABASE_URL = os.getenv("DATABASE_URL", "")
    if not DATABASE_URL:
        logger.error("No DATABASE_URL found in settings or environment")
        raise

# Create engine
try:
    engine = create_engine(DATABASE_URL, poolclass=NullPool)
    logger.info("Database engine created successfully")
except Exception as e:
    logger.error(f"Failed to create database engine: {e}")
    raise

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Error during DB session: {e}")
        raise
    finally:
        db.close()
