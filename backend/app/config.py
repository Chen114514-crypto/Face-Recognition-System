from pydantic_settings import BaseSettings
from typing import Optional
class Settings(BaseSettings):
    DATABASE_URL: str = "mysql+pymysql://att_user:att_pass123@localhost:3306/attendance_db?charset=utf8mb4"
    REDIS_URL: str = "redis://localhost:6379/0"
    SECRET_KEY: str = "face-attendance-secret-key-2024"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  
    FACE_TOLERANCE: float = 0.6       
    FACE_PHOTO_DIR: str = "/app/face_photos"
    WORKERS: int = 4   
    LATE_THRESHOLD_MINUTES: int = 15  
    class Config:
        env_file = ".env"
settings = Settings()
