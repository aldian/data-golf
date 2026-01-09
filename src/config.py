"""Configuration management for DataGolf API project."""
import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Configuration
    datagolf_api_key: str = os.getenv("DATAGOLF_API_KEY", "")
    api_base_url: str = os.getenv("API_BASE_URL", "https://feeds.datagolf.com")
    api_rate_limit: float = float(os.getenv("API_RATE_LIMIT", "1"))
    api_timeout: int = int(os.getenv("API_TIMEOUT", "30"))
    api_max_retries: int = int(os.getenv("API_MAX_RETRIES", "3"))
    
    # Database Configuration
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///datagolf.db")
    
    # Logging Configuration
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: str = os.getenv("LOG_FILE", "logs/datagolf.log")
    
    # Project paths
    project_root: Path = Path(__file__).parent.parent
    data_dir: Path = project_root / "data"
    logs_dir: Path = project_root / "logs"
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        """Initialize settings and create necessary directories."""
        super().__init__(**kwargs)
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)


# Global settings instance
settings = Settings()
