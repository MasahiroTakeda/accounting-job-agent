from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path

class Settings(BaseSettings):
    """アプリケーション設定"""
    
    # データベース設定
    DATABASE_URL: str = "sqlite:///./accounting_jobs.db"  # デフォルトはSQLite
    
    # セキュリティ設定
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # OpenAI API設定
    OPENAI_API_KEY: Optional[str] = None
    
    # アプリケーション設定
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # ページネーション設定
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# グローバル設定インスタンス
settings = Settings()
