"""
Central application configuration.
All values are read from environment variables (see .env.example).

Deployment target: Vercel (frontend) + Railway (backend) + Supabase
(Postgres database) + Firebase (Auth + Storage only -- not Firestore).
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ENV: str = "development"
    FRONTEND_ORIGIN: str = "http://localhost:3000"

    # Supabase gives you a standard Postgres connection string --
    # Project Settings > Database > Connection string (URI).
    DATABASE_URL: str = "postgresql://postgres:password@db.xxxxxxxxxxxx.supabase.co:5432/postgres"

    FIREBASE_SERVICE_ACCOUNT_PATH: str = "./firebase-service-account.json"
    # Optional alternative to the path above: paste the full service-account
    # JSON as one env var. Used automatically when set (see firebase_init.py).
    # Handy for hosts without file uploads on the free tier.
    FIREBASE_SERVICE_ACCOUNT_JSON: str = ""

    # Railway's Nixpacks build installs the `tesseract` system binary (see
    # nixpacks.toml), so local OCR works out of the box there -- unlike a
    # serverless host. Set True only if you'd rather use Google Vision.
    USE_GOOGLE_VISION: bool = False
    GOOGLE_APPLICATION_CREDENTIALS: str = "./gcp-vision-service-account.json"
    # Same pattern as Firebase above: paste the GCP Vision service-account
    # JSON as one env var instead of a file path, if you enable Vision.
    GOOGLE_VISION_CREDENTIALS_JSON: str = ""

    FIREBASE_STORAGE_BUCKET: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
