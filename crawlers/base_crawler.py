import requests
from bs4 import BeautifulSoup
from abc import ABC, abstractmethod
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class BaseCrawler(ABC):
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    @abstractmethod
    def get_recent_games(self, count: int = 20) -> List[Dict[str, Any]]:
        pass
    
    def _get(self, url: str, params: Dict = None) -> requests.Response:
        try:
            response = self.session.get(
                url,
                params=params,
                timeout=self.timeout,
                headers=self.headers
            )
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            raise
    
    def _parse_html(self, html: str) -> BeautifulSoup:
        return BeautifulSoup(html, 'html.parser')
    
    def _clean_text(self, text: str) -> str:
        if not text:
            return ''
        return ' '.join(text.strip().split())
