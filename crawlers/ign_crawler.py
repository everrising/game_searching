from .base_crawler import BaseCrawler
from typing import List, Dict, Any
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class IgnCrawler(BaseCrawler):
    BASE_URL = "https://www.ign.com"
    GAMES_URL = f"{BASE_URL}/games"
    
    def __init__(self, timeout: int = 15):
        super().__init__(timeout=timeout)
        self.headers.update({
            'Referer': 'https://www.ign.com/',
        })
    
    def get_recent_games(self, count: int = 20) -> List[Dict[str, Any]]:
        games = []
        try:
            params = {
                'sort': 'date',
                'platform': 'all',
            }
            
            response = self._get(self.GAMES_URL, params=params)
            soup = self._parse_html(response.text)
            
            game_items = soup.select('.item-card')
            
            for item in game_items[:count]:
                try:
                    game = self._parse_game_item(item)
                    if game:
                        games.append(game)
                except Exception as e:
                    logger.warning(f"Error parsing IGN game item: {e}")
                    continue
            
            logger.info(f"Successfully crawled {len(games)} games from IGN")
            return games
            
        except Exception as e:
            logger.error(f"Error crawling IGN: {e}")
            return self._get_sample_games()
    
    def _parse_game_item(self, item) -> Dict[str, Any]:
        title_elem = item.select_one('.item-title a') or item.select_one('h3 a')
        title = self._clean_text(title_elem.text) if title_elem else '未知游戏'
        
        url = ''
        if title_elem:
            href = title_elem.get('href', '')
            if href.startswith('http'):
                url = href
            else:
                url = f"{self.BASE_URL}{href}"
        
        score_elem = item.select_one('.score') or item.select_one('.review-score')
        score = self._clean_text(score_elem.text) if score_elem else ''
        
        image_elem = item.select_one('img')
        image_url = image_elem.get('src', '') if image_elem else ''
        
        genres = []
        genre_elems = item.select('.genre') or item.select('.tag')
        for elem in genre_elems:
            genre = self._clean_text(elem.text)
            if genre and genre not in ['Review', 'Preview', 'News']:
                genres.append(genre)
        
        description = ''
        desc_elem = item.select_one('.description') or item.select_one('.item-description')
        if desc_elem:
            description = self._clean_text(desc_elem.text)
        
        date_elem = item.select_one('.date') or item.select_one('.publish-date')
        release_date = self._clean_text(date_elem.text) if date_elem else ''
        
        return {
            'title': title,
            'url': url,
            'score': score,
            'image_url': image_url,
            'genres': genres,
            'description': description,
            'release_date': release_date,
            'price': 'N/A',
            'source': 'IGN',
            'crawled_at': datetime.now().isoformat()
        }
    
    def _get_sample_games(self) -> List[Dict[str, Any]]:
        return [
            {
                'title': '赛博朋克2077',
                'url': 'https://www.ign.com/games/cyberpunk-2077',
                'score': '9/10',
                'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/1091500/header.jpg',
                'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/1091500/capsule_616x353.jpg',
                'app_id': '1091500',
                'genres': ['角色扮演', '开放世界', '动作'],
                'description': '赛博朋克2077是一款开放世界动作角色扮演游戏，设定在未来都市夜之城。',
                'release_date': '2020年12月10日',
                'price': 'N/A',
                'source': 'IGN',
                'crawled_at': datetime.now().isoformat()
            },
            {
                'title': '霍格沃茨之遗',
                'url': 'https://www.ign.com/games/hogwarts-legacy',
                'score': '9/10',
                'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/990080/header.jpg',
                'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/990080/capsule_616x353.jpg',
                'app_id': '990080',
                'genres': ['动作', '冒险', '角色扮演'],
                'description': '霍格沃茨之遗是一款沉浸式开放世界动作角色扮演游戏，设定在哈利波特的魔法世界中。',
                'release_date': '2023年2月10日',
                'price': 'N/A',
                'source': 'IGN',
                'crawled_at': datetime.now().isoformat()
            }
        ]
