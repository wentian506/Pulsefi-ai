"""
Central application configuration.
All values are read from environment variables (see .env.example).

Deployment target: Vercel (frontend) + Railway (backend) + Supabase
(Postgres database + Auth + Storage). Firebase has been removed.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ENV: str = "development"
    FRONTEND_ORIGIN: str = "http://localhost:3000"

    # Supabase gives you a standard Postgres connection string --
    # Project Settings > Database > Connection string (URI).
    DATABASE_URL: str = "postgresql://postgres:password@db.xxxxxxxxxxxx.supabase.co:5432/postgres"

    # Supabase project URL and keys --
    # Project Settings > API > Project URL / anon key / service_role key / JWT Secret.
    SUPABASE_URL: str = "https://xxxxxxxxxxxx.supabase.co"
    SUPABASE_SERVICE_ROLE_KEY: str = ""
    # JWT secret used to verify tokens issued by Supabase Auth.
    # Found at: Project Settings > API > JWT Settings > JWT Secret
    SUPABASE_JWT_SECRET: str = ""

    # Supabase Storage bucket name for uploaded documents.
    SUPABASE_STORAGE_BUCKET: str = "documents"

    # OCR: false (default) = local Tesseract. Railway installs the `tesseract`
    # system binary automatically via nixpacks.toml.
    # true = Google Vision instead (needs a GCP key, higher accuracy on noisy photos).
    USE_GOOGLE_VISION: bool = False
    GOOGLE_APPLICATION_CREDENTIALS: str = "./gcp-vision-service-account.json"
    GOOGLE_VISION_CREDENTIALS_JSON: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
