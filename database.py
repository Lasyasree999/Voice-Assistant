"""
backend/database.py
SQLAlchemy Base only. All models are defined inside backend/models/.
"""
from sqlalchemy.orm import declarative_base

Base = declarative_base()
