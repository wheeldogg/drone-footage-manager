import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration"""

    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    PORT = int(os.environ.get('PORT', 5000))

    # File upload settings
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff', 'webp', 'dng', 'raw'}

    # Paths
    BASE_DIR = Path(__file__).parent
    UPLOAD_FOLDER = BASE_DIR / 'static' / 'uploads'
    TEMP_FOLDER = BASE_DIR / 'temp'

    # Dropbox settings
    DROPBOX_BASE = Path.home() / 'Dropbox' / 'DroneFootage'

    # Image processing defaults
    DEFAULT_JPEG_QUALITY = 98
    MAX_IMAGE_SIZE = 4096  # Maximum dimension for processed images
    INSTAGRAM_MAX_SIZE = 1080  # Instagram's recommended size

    # AI settings (optional)
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    USE_AI = bool(OPENAI_API_KEY)

    # Instagram optimization settings
    INSTAGRAM_PRESETS = {
        'default_quality': 98,
        'default_format': 'square',
        'auto_optimize': True,
        'preserve_metadata': False
    }

    # Processing limits
    MAX_BATCH_SIZE = 50  # Maximum number of images in batch processing
    PROCESSING_TIMEOUT = 300  # Seconds

    # Cache settings
    CACHE_ENABLED = True
    CACHE_TIMEOUT = 3600  # 1 hour

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY')  # Must be set in production

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    WTF_CSRF_ENABLED = False

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config():
    """Get configuration based on environment"""
    env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])