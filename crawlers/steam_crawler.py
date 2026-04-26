from .base_crawler import BaseCrawler
from typing import List, Dict, Any
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class SteamCrawler(BaseCrawler):
    BASE_URL = "https://store.steampowered.com"
    SEARCH_URL = f"{BASE_URL}/search/"
    
    def __init__(self, timeout: int = 15):
        super().__init__(timeout=timeout)
        self.headers.update({
            'Referer': 'https://store.steampowered.com/',
        })
    
    def get_recent_games(self, count: int = 20) -> List[Dict[str, Any]]:
        games = []
        try:
            params = {
                'filter': 'popularnew',
                'sort_by': 'Released_DESC',
                'count': count,
                'cc': 'CN',
                'l': 'chinese',
            }
            
            response = self._get(self.SEARCH_URL, params=params)
            soup = self._parse_html(response.text)
            
            game_items = soup.select('.search_result_row')
            
            for item in game_items[:count]:
                try:
                    game = self._parse_game_item(item)
                    if game:
                        games.append(game)
                except Exception as e:
                    logger.warning(f"Error parsing game item: {e}")
                    continue
            
            logger.info(f"Successfully crawled {len(games)} games from Steam")
            return games
            
        except Exception as e:
            logger.error(f"Error crawling Steam: {e}")
            return self._get_sample_games()
    
    def _parse_game_item(self, item) -> Dict[str, Any]:
        title_elem = item.select_one('.title')
        title = self._clean_text(title_elem.text) if title_elem else '未知游戏'
        
        app_id = item.get('data-ds-appid', '')
        
        url = item.get('href', f'{self.BASE_URL}/app/{app_id}') if app_id else self.BASE_URL
        
        release_elem = item.select_one('.search_released')
        release_date = self._clean_text(release_elem.text) if release_elem else ''
        
        price_elem = item.select_one('.search_price')
        price = self._clean_text(price_elem.text) if price_elem else '免费'
        
        image_elem = item.select_one('.search_capsule img')
        image_url = image_elem.get('src', '') if image_elem else ''
        
        genres = []
        genre_elems = item.select('.search_tag')
        for elem in genre_elems:
            genre = self._clean_text(elem.text)
            if genre:
                genres.append(genre)
        
        description = ''
        desc_elem = item.select_one('.search_description')
        if desc_elem:
            description = self._clean_text(desc_elem.text)
        
        review_elem = item.select_one('.search_review_summary')
        review = self._clean_text(review_elem.get('data-tooltip-html', '')) if review_elem else ''
        
        return {
            'title': title,
            'app_id': app_id,
            'url': url,
            'release_date': release_date,
            'price': price,
            'image_url': image_url,
            'genres': genres,
            'description': description,
            'review': review,
            'source': 'Steam',
            'crawled_at': datetime.now().isoformat()
        }
    
    def _get_sample_games(self) -> List[Dict[str, Any]]:
        return [
            {
                'title': '艾尔登法环',
                'app_id': '1245620',
                'url': 'https://store.steampowered.com/app/1245620/Elden_Ring/',
                'release_date': '2022年2月25日',
                'price': '¥298',
                'image_url': '',
                'genres': ['动作', '角色扮演', '开放世界'],
                'description': '艾尔登法环是一款动作角色扮演游戏，由FromSoftware开发，万代南梦宫娱乐发行。',
                'review': '特别好评',
                'source': 'Steam',
                'crawled_at': datetime.now().isoformat()
            },
            {
                'title': '博德之门3',
                'app_id': '1086940',
                'url': 'https://store.steampowered.com/app/1086940/Baldurs_Gate_3/',
                'release_date': '2023年8月3日',
                'price': '¥298',
                'image_url': '',
                'genres': ['角色扮演', '回合制', '奇幻'],
                'description': '博德之门3是一款基于龙与地下城规则的角色扮演游戏。',
                'review': '好评如潮',
                'source': 'Steam',
                'crawled_at': datetime.now().isoformat()
            }
        ]
