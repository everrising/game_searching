import os
from typing import Optional

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    LLM_PROVIDER = os.environ.get('LLM_PROVIDER', 'mock')
    
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', None)
    OPENAI_MODEL = os.environ.get('OPENAI_MODEL', 'gpt-3.5-turbo')
    
    CRAWLER_TIMEOUT = int(os.environ.get('CRAWLER_TIMEOUT', 15))
    CRAWLER_MAX_RETRIES = int(os.environ.get('CRAWLER_MAX_RETRIES', 3))
    
    STEAM_ENABLED = os.environ.get('STEAM_ENABLED', 'true').lower() == 'true'
    IGN_ENABLED = os.environ.get('IGN_ENABLED', 'true').lower() == 'true'
    
    MAX_GAMES_PER_SOURCE = int(os.environ.get('MAX_GAMES_PER_SOURCE', 20))
    MAX_RECOMMENDATIONS = int(os.environ.get('MAX_RECOMMENDATIONS', 5))
    
    DEBUG = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    
    @classmethod
    def get(cls, key: str, default: Optional[str] = None) -> Optional[str]:
        return getattr(cls, key, default) or os.environ.get(key, default)
