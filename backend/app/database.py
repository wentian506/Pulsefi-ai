"""
SQLAlchemy engine / session setup for PostgreSQL (Supabase-hosted).

Supabase gives you a standard Postgres connection string, so this is the
same SQLAlchemy setup you'd use against any Postgres host (Neon, RDS, a
local instance, etc.) -- nothing Supabase-specific beyond DATABASE_URL.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

# Some hosts (Supabase's connection-pooler string included, on older
# formats) use the legacy "postgres://" scheme; SQLAlchemy 2.x + psycopg2
# wants "postgresql://". Normalize here so pasting whichever string a
# dashboard gives you always works.
_db_url = settings.DATABASE_URL
if _db_url.startswith("postgres://"):
    _db_url = _db_url.replace("postgres://", "postgresql://", 1)

engine = create_engine(_db_url, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
