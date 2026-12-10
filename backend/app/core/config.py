import os
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict

# Prevent Windows hf_xet CDN errors and symlink warnings when downloading Hugging Face models
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

# Repo root is two levels above backend/app/core/config.py -> backend/app/core -> backend/app -> backend -> root
REPO_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = REPO_ROOT / "backend"


class Settings(BaseSettings):
    APP_NAME: str = "SentinelKid"
    APP_ENV: str = "development"
    DEBUG: bool = True

    DATABASE_URL: str = f"sqlite:///{(BACKEND_DIR / 'sentinelkid.db').as_posix()}"

    JWT_SECRET_KEY: str = "sentinelkid-local-dev-secret-change-for-production-2026"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 720

    FRONTEND_URL: str = "http://localhost:5173"
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    BACKEND_HOST: str = "127.0.0.1"
    BACKEND_PORT: int = 8000

    AI_ENGINE_ENABLED: bool = True
    AI_UNLOAD_BETWEEN_STAGES: bool = True
    CLIP_MODEL_ID: str = "openai/clip-vit-base-patch32"
    NSFW_MODEL_ID: str = "Falconsai/nsfw_image_detection"
    WHISPER_MODEL_SIZE: str = "tiny"
    TOXIC_TEXT_MODEL_ID: str = "MoritzLaurer/xtremedistil-l6-h256-zeroshot-v1.1-all-33"
    TEMP_CLIP_DIR: str = str(BACKEND_DIR / "tmp_clips")
    CLIP_MAX_DURATION_SECONDS: int = 15
    CLIP_RETENTION_SECONDS: int = 0
    DEFAULT_FRAME_SAMPLE_INTERVAL: int = 4
    ADAPTIVE_SAMPLE_INTERVAL: int = 2
    MAX_FRAMES_PER_VIDEO: int = 4
    CONFIDENCE_UNCERTAIN_LOW: float = 0.40
    CONFIDENCE_UNCERTAIN_HIGH: float = 0.72
    SIMULATION_MODE_ALLOWED: bool = True

    RATE_LIMIT_AUTH: str = "20/minute"
    RATE_LIMIT_API: str = "120/minute"

    # Heartbeat timeout in seconds before a device is considered limited or offline
    HEARTBEAT_LIMITED_SECONDS: int = 45
    HEARTBEAT_OFFLINE_SECONDS: int = 90

    model_config = SettingsConfigDict(
        env_file=str(REPO_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def resolved_temp_clip_dir(self) -> Path:
        p = Path(self.TEMP_CLIP_DIR)
        if not p.is_absolute():
            return (REPO_ROOT / p).resolve()
        return p.resolve()

    @property
    def resolved_database_url(self) -> str:
        url = self.DATABASE_URL
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql://", 1)
        if url.startswith("sqlite:///./"):
            rel_path = url.replace("sqlite:///./", "", 1)
            abs_path = (REPO_ROOT / rel_path).resolve()
            return f"sqlite:///{abs_path.as_posix()}"
        return url

    @property
    def database_engine_name(self) -> str:
        url = self.resolved_database_url.lower()
        if url.startswith("postgresql"):
            return "postgresql"
        if url.startswith("sqlite"):
            return "sqlite"
        return "other"

    @property
    def cors_origins(self) -> List[str]:
        origins = [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]
        if self.FRONTEND_URL and self.FRONTEND_URL not in origins:
            origins.append(self.FRONTEND_URL)
        return origins


settings = Settings()
