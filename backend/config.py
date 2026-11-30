import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    PORT: int = int(os.environ.get("PORT", 4000))
    HOST: str = os.environ.get("HOST", "0.0.0.0")
    DEBUG: bool = os.environ.get("DEBUG", "false").lower() == "true"
    IS_VERCEL: bool = bool(os.environ.get("VERCEL"))

    # Database Backend Selection ("postgres" for PostgreSQL-only, or "mongodb")
    DATA_BACKEND: str = os.environ.get("DATA_BACKEND", "postgres").strip().lower()

    # PostgreSQL (Authentication, Users, Products, Carts, Orders, Newsletter)
    POSTGRES_DSN: str = (
        os.environ.get("POSTGRES_DSN")
        or os.environ.get("DATABASE_URL")
        or os.environ.get("POSTGRES_URL")
        or "postgresql://postgres:postgres@localhost:5432/ecommerce"
    )

    # Optional MongoDB / pymongo (only used when DATA_BACKEND=mongodb)
    MONGO_URI: str = os.environ.get("MONGO_URI", "mongodb://127.0.0.1:27017")
    MONGO_DB: str = os.environ.get("MONGO_DB", "e-commerce")

    # Auth & Security
    JWT_SECRET: str = os.environ.get("JWT_SECRET", "shobby_ecommerce_jwt_secret_key_2026_secure")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_SECONDS: int = int(os.environ.get("JWT_EXPIRY_SECONDS", 60 * 60 * 24 * 7))

    # Media / Uploads
    SEED_IMAGES_DIR: Path = BASE_DIR / "upload" / "images"
    UPLOAD_FOLDER: Path = Path(
        os.environ.get(
            "UPLOAD_FOLDER",
            "/tmp/shobby_uploads" if IS_VERCEL else str(SEED_IMAGES_DIR),
        )
    )
    ALLOWED_EXTENSIONS: set[str] = {"png", "jpg", "jpeg", "webp", "gif"}
    PUBLIC_BASE_URL: str = os.environ.get(
        "PUBLIC_BASE_URL",
        "/api" if IS_VERCEL else f"http://localhost:{PORT}",
    )


settings = Settings()
