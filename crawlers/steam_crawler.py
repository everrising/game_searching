from .base_crawler import BaseCrawler
from typing import List, Dict, Any
import logging
from datetime import datetime
import re

logger = logging.getLogger(__name__)

TITLE_GENRE_KEYWORDS = {
    '动作': ['战斗', '打击', '格斗', '动作', 'action', 'warrior', 'ninja', 'samurai', '战士', '刺客'],
    '冒险': ['冒险', '探险', 'adventure', '探索', '解谜', 'puzzle', '迷宫', 'quest'],
    '角色扮演': ['rpg', '角色扮演', 'role', '养成', '幻想', 'fantasy', '史诗', '传说', '英雄'],
    '射击': ['射击', 'shooter', 'fps', 'tps', '枪战', '打枪', '狙击', '枪'],
    '策略': ['策略', '战棋', '战略', 'strategy', '战术', '塔防', 'defense', '模拟'],
    '恐怖': ['恐怖', 'horror', '惊悚', 'scary', '生存', 'survival', '丧尸', '僵尸', '幽灵', '鬼'],
    '休闲': ['休闲', 'casual', '放松', '轻松', '放置', 'idle', '益智', '拼图'],
    '模拟': ['模拟', 'sim', '经营', '建造', 'city', '农场', '工厂', '生活'],
    '体育': ['体育', 'sport', '足球', '篮球', '网球', '赛车', '竞速', 'race'],
    '开放世界': ['开放世界', 'open world', '沙盒', 'sandbox', '自由', '探索'],
    '独立游戏': ['独立', 'indie', '像素', '复古', '创意'],
    '多人': ['多人', 'multiplayer', '联机', '合作', 'coop', '对战', '竞技'],
}

class SteamCrawler(BaseCrawler):
    BASE_URL = "https://store.steampowered.com"
    SEARCH_URL = f"{BASE_URL}/search/"
    
    def __init__(self, timeout: int = 15):
        super().__init__(timeout=timeout)
        self.headers.update({
            'Referer': 'https://store.steampowered.com/',
        })
    
    def search_games(self, keywords: List[str], count: int = 20) -> List[Dict[str, Any]]:
        if not keywords:
            return self.get_recent_games(count)
        
        games = []
        seen_app_ids = set()
        
        search_terms = [' '.join(keywords)]
        if len(keywords) > 1:
            search_terms.extend(keywords)
        
        for term in search_terms:
            if len(games) >= count:
                break
            
            try:
                params = {
                    'term': term,
                    'count': min(count, 30),
                    'cc': 'CN',
                    'l': 'chinese',
                }
                
                logger.info(f"Searching Steam with keyword: {term}")
                response = self._get(self.SEARCH_URL, params=params)
                soup = self._parse_html(response.text)
                
                game_items = soup.select('.search_result_row')
                
                for item in game_items:
                    if len(games) >= count:
                        break
                    
                    try:
                        game = self._parse_game_item(item)
                        if game and game.get('app_id') and game['app_id'] not in seen_app_ids:
                            seen_app_ids.add(game['app_id'])
                            game['search_keyword'] = term
                            games.append(game)
                    except Exception as e:
                        logger.warning(f"Error parsing game item: {e}")
                        continue
                
            except Exception as e:
                logger.error(f"Error searching Steam with '{term}': {e}")
                continue
        
        logger.info(f"Found {len(games)} games from Steam search (keywords: {keywords})")
        
        if not games:
            return self.get_recent_games(count)
        
        return games
    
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
                        game['search_keyword'] = 'recent'
                        games.append(game)
                except Exception as e:
                    logger.warning(f"Error parsing game item: {e}")
                    continue
            
            logger.info(f"Successfully crawled {len(games)} recent games from Steam")
            return games
            
        except Exception as e:
            logger.error(f"Error crawling Steam: {e}")
            return self._get_sample_games()
    
    def _infer_genres_from_title(self, title: str, description: str = '') -> List[str]:
        inferred = set()
        text = f"{title} {description}".lower()
        
        for genre, keywords in TITLE_GENRE_KEYWORDS.items():
            for keyword in keywords:
                if keyword.lower() in text:
                    inferred.add(genre)
                    break
        
        return list(inferred)
    
    def _get_steam_image_url(self, app_id: str, image_type: str = 'header') -> str:
        if not app_id:
            return ''
        
        image_urls = {
            'header': f'https://cdn.akamai.steamstatic.com/steam/apps/{app_id}/header.jpg',
            'capsule': f'https://cdn.akamai.steamstatic.com/steam/apps/{app_id}/capsule_616x353.jpg',
            'capsule_small': f'https://cdn.akamai.steamstatic.com/steam/apps/{app_id}/capsule_184x69.jpg',
        }
        return image_urls.get(image_type, image_urls['header'])
    
    def _parse_game_item(self, item) -> Dict[str, Any]:
        title_elem = item.select_one('.title')
        title = self._clean_text(title_elem.text) if title_elem else '未知游戏'
        
        app_id = item.get('data-ds-appid', '')
        bundle_id = item.get('data-ds-bundleid', '')
        
        if bundle_id and not app_id:
            logger.debug(f"Skipping bundle without app_id: {title} (bundle_id: {bundle_id})")
            return None
        
        if ',' in app_id:
            logger.debug(f"Skipping item with multiple app_ids: {title} (app_ids: {app_id})")
            return None
        
        url = item.get('href', f'{self.BASE_URL}/app/{app_id}') if app_id else self.BASE_URL
        
        release_elem = item.select_one('.search_released')
        release_date = self._clean_text(release_elem.text) if release_elem else ''
        
        price = self._extract_price(item)
        
        if not price or '免费' in price or 'Free' in price:
            price = '免费'
        
        image_elem = item.select_one('.search_capsule img')
        image_url = image_elem.get('src', '') if image_elem else ''
        
        if not image_url and app_id:
            image_url = self._get_steam_image_url(app_id, 'header')
        
        capsule_image = ''
        if app_id:
            capsule_image = self._get_steam_image_url(app_id, 'capsule')
        
        genres = []
        genre_elems = item.select('.search_tag')
        for elem in genre_elems:
            genre = self._clean_text(elem.text)
            if genre:
                genres.append(genre)
        
        if not genres:
            inferred = self._infer_genres_from_title(title, '')
            if inferred:
                genres = inferred
                logger.debug(f"Inferred genres for '{title}': {genres}")
        
        description = ''
        desc_elem = item.select_one('.search_description')
        if desc_elem:
            description = self._clean_text(desc_elem.text)
        
        review_elem = item.select_one('.search_review_summary')
        review = self._clean_text(review_elem.get('data-tooltip-html', '')) if review_elem else ''
        
        if not genres and description:
            inferred = self._infer_genres_from_title(title, description)
            if inferred:
                genres = inferred
        
        return {
            'title': title,
            'app_id': app_id,
            'bundle_id': bundle_id,
            'url': url,
            'release_date': release_date,
            'price': price,
            'image_url': image_url,
            'capsule_image': capsule_image,
            'genres': genres,
            'description': description,
            'review': review,
            'source': 'Steam',
            'inferred_genres': len(genre_elems) == 0 and len(genres) > 0,
            'crawled_at': datetime.now().isoformat()
        }
    
    def _extract_price(self, item) -> str:
        final_price_elem = item.select_one('.discount_final_price')
        if final_price_elem:
            final_price = self._clean_text(final_price_elem.text)
            if final_price and self._is_valid_price(final_price):
                return final_price
        
        original_price_elem = item.select_one('.discount_original_price')
        if original_price_elem:
            original_price = self._clean_text(original_price_elem.text)
            if original_price and self._is_valid_price(original_price):
                return original_price
        
        price_elem = item.select_one('.search_price')
        if price_elem:
            price_text = self._clean_text(price_elem.text)
            
            if not price_text:
                return '免费'
            
            if '免费' in price_text or 'Free' in price_text:
                return '免费'
            
            prices = re.findall(r'[¥$€£]?\s*\d+(?:[.,]\d+)?', price_text)
            if prices:
                valid_prices = [p for p in prices if self._is_valid_price(p)]
                if valid_prices:
                    return valid_prices[-1] if len(valid_prices) > 1 else valid_prices[0]
            
            if price_text:
                return price_text
        
        return '免费'
    
    def _is_valid_price(self, price_text: str) -> bool:
        if not price_text:
            return False
        
        price_lower = price_text.lower()
        
        bundle_keywords = ['bundle', 'pack', 'edition', '包含', '个游戏', 'games', 'dlc', '原声带', 'soundtrack']
        for keyword in bundle_keywords:
            if keyword in price_lower:
                return False
        
        has_currency = bool(re.search(r'[¥$€£]', price_text))
        has_number = bool(re.search(r'\d', price_text))
        
        return has_currency and has_number
    
    def _get_sample_games(self) -> List[Dict[str, Any]]:
        return [
            {
                'title': '艾尔登法环',
                'app_id': '1245620',
                'url': 'https://store.steampowered.com/app/1245620/Elden_Ring/',
                'release_date': '2022年2月25日',
                'price': '¥298',
                'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/1245620/header.jpg',
                'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/1245620/capsule_616x353.jpg',
                'genres': ['动作', '角色扮演', '开放世界'],
                'description': '艾尔登法环是一款动作角色扮演游戏，由FromSoftware开发，万代南梦宫娱乐发行。',
                'review': '特别好评',
                'source': 'Steam',
                'inferred_genres': False,
                'crawled_at': datetime.now().isoformat()
            },
            {
                'title': '博德之门3',
                'app_id': '1086940',
                'url': 'https://store.steampowered.com/app/1086940/Baldurs_Gate_3/',
                'release_date': '2023年8月3日',
                'price': '¥298',
                'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/1086940/header.jpg',
                'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/1086940/capsule_616x353.jpg',
                'genres': ['角色扮演', '回合制', '奇幻'],
                'description': '博德之门3是一款基于龙与地下城规则的角色扮演游戏。',
                'review': '好评如潮',
                'source': 'Steam',
                'inferred_genres': False,
                'crawled_at': datetime.now().isoformat()
            }
        ]
