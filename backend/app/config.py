import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')

    # OpenClaw配置
    OPENCLAW_BASE_URL = os.getenv('OPENCLAW_BASE_URL', 'http://localhost:8000')

    # MiniMax配置
    MINIMAX_API_KEY = os.getenv('MINIMAX_API_KEY', '')

    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///hot_hunter.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
