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
    
    def _parse_game_item(self, item) -> Dict[str, Any]:
        title_elem = item.select_one('.title')
        title = self._clean_text(title_elem.text) if title_elem else '未知游戏'
        
        app_id = item.get('data-ds-appid', '')
        
        url = item.get('href', f'{self.BASE_URL}/app/{app_id}') if app_id else self.BASE_URL
        
        release_elem = item.select_one('.search_released')
        release_date = self._clean_text(release_elem.text) if release_elem else ''
        
        price_elem = item.select_one('.search_price')
        price = self._clean_text(price_elem.text) if price_elem else '免费'
        
        if not price or '免费' in price:
            price = '免费'
        
        image_elem = item.select_one('.search_capsule img')
        image_url = image_elem.get('src', '') if image_elem else ''
        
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
            'url': url,
            'release_date': release_date,
            'price': price,
            'image_url': image_url,
            'genres': genres,
            'description': description,
            'review': review,
            'source': 'Steam',
            'inferred_genres': len(genre_elems) == 0 and len(genres) > 0,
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
                'inferred_genres': False,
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
                'inferred_genres': False,
                'crawled_at': datetime.now().isoformat()
            }
        ]
