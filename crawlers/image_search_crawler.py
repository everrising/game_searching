import requests
from bs4 import BeautifulSoup
import logging
from typing import List, Dict, Any, Optional
import re
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)

class ImageSearchCrawler:
    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def search_game_image(self, game_title: str, genres: List[str] = None) -> Optional[str]:
        search_queries = [
            f"{game_title} game cover",
            f"{game_title} video game",
            f"{game_title} official art",
        ]
        
        if genres:
            for genre in genres[:2]:
                search_queries.append(f"{game_title} {genre} game")
        
        for query in search_queries:
            try:
                image_url = self._search_duckduckgo_image(query)
                if image_url:
                    logger.info(f"Found image for '{game_title}' using query: {query}")
                    return image_url
            except Exception as e:
                logger.warning(f"Failed to search image with query '{query}': {e}")
                continue
        
        return None
    
    def _search_duckduckgo_image(self, query: str) -> Optional[str]:
        try:
            search_url = f"https://duckduckgo.com/html/?q={quote_plus(query + ' game cover image')}&iax=images&ia=images"
            
            response = self.session.get(
                search_url,
                timeout=self.timeout,
                headers={
                    **self.headers,
                    'Referer': 'https://duckduckgo.com/'
                }
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            image_urls = []
            
            for img in soup.find_all('img', {'class': 'tile--img__img'}):
                src = img.get('data-src') or img.get('src')
                if src and self._is_valid_image_url(src):
                    image_urls.append(src)
            
            for a_tag in soup.find_all('a', {'class': 'tile--img'}):
                href = a_tag.get('href')
                if href:
                    img_match = re.search(r'[&\?]imgurl=([^&]+)', href)
                    if img_match:
                        from urllib.parse import unquote
                        img_url = unquote(img_match.group(1))
                        if self._is_valid_image_url(img_url):
                            image_urls.append(img_url)
            
            valid_urls = [url for url in image_urls if url and not url.startswith('data:')]
            
            if valid_urls:
                return valid_urls[0]
            
            return None
            
        except Exception as e:
            logger.warning(f"DuckDuckGo image search failed for '{query}': {e}")
            return None
    
    def _is_valid_image_url(self, url: str) -> bool:
        if not url:
            return False
        
        invalid_extensions = ['.svg', '.gif']
        for ext in invalid_extensions:
            if ext.lower() in url.lower()[-10:]:
                return False
        
        return True
    
    def search_steam_game(self, game_title: str) -> Optional[Dict[str, Any]]:
        try:
            search_url = f"https://store.steampowered.com/search/suggest?term={quote_plus(game_title)}&f=games&cc=CN&l=schinese"
            
            response = self.session.get(
                search_url,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for link in soup.find_all('a', {'class': 'match ds_collapse_flag'}):
                app_id = link.get('data-ds-appid')
                if app_id:
                    title = link.find('div', {'class': 'match_name'})
                    title_text = title.get_text(strip=True) if title else ''
                    
                    capsule_image = f"https://cdn.akamai.steamstatic.com/steam/apps/{app_id}/capsule_616x353.jpg"
                    image_url = f"https://cdn.akamai.steamstatic.com/steam/apps/{app_id}/header.jpg"
                    
                    return {
                        'app_id': app_id,
                        'title': title_text,
                        'capsule_image': capsule_image,
                        'image_url': image_url,
                        'url': f"https://store.steampowered.com/app/{app_id}/"
                    }
            
            return None
            
        except Exception as e:
            logger.warning(f"Steam game search failed for '{game_title}': {e}")
            return None
    
    def get_game_images(self, game_title: str, genres: List[str] = None) -> Dict[str, Any]:
        result = {
            'capsule_image': '',
            'image_url': '',
            'source': ''
        }
        
        steam_result = self.search_steam_game(game_title)
        if steam_result:
            result.update({
                'capsule_image': steam_result['capsule_image'],
                'image_url': steam_result['image_url'],
                'source': 'Steam',
                'app_id': steam_result.get('app_id'),
                'url': steam_result.get('url')
            })
            logger.info(f"Found Steam images for '{game_title}'")
            return result
        
        image_url = self.search_game_image(game_title, genres)
        if image_url:
            result.update({
                'capsule_image': image_url,
                'image_url': image_url,
                'source': 'ImageSearch'
            })
            logger.info(f"Found web images for '{game_title}' from ImageSearch")
            return result
        
        logger.warning(f"No images found for '{game_title}'")
        return result
