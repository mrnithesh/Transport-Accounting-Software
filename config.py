import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'transport-accounting-secret-key-2025'
    DATABASE_PATH = os.environ.get('DATABASE_PATH') or 'transport.db'
    DEBUG = os.environ.get('DEBUG') or True
    
    # Default admin credentials
    DEFAULT_ADMIN_USERNAME = 'admin'
    DEFAULT_ADMIN_PASSWORD = 'admin'
