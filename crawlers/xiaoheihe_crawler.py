from .base_crawler import BaseCrawler
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime, date
import re
import json
import time

logger = logging.getLogger(__name__)


class XiaoheiheCrawler(BaseCrawler):
    BASE_URL = "https://xiaoheihe.cn"
    SEARCH_URL = f"{BASE_URL}/search/result"
    GAME_DETAIL_URL = f"{BASE_URL}/game"
    
    PRICE_HISTORY_API = "https://api.xiaoheihe.cn/game/price_history/"
    GAME_INFO_API = "https://api.xiaoheihe.cn/game/get_game_detail/"
    
    def __init__(self, timeout: int = 20):
        super().__init__(timeout=timeout)
        self.headers.update({
            'Referer': 'https://xiaoheihe.cn/',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
        self._price_cache: Dict[str, Dict[str, Any]] = {}
        self._cache_ttl = 3600
    
    def get_recent_games(self, count: int = 20) -> List[Dict[str, Any]]:
        logger.warning("XiaoheiheCrawler.get_recent_games is not implemented, returning empty list")
        return []
    
    def search_game(self, game_name: str, steam_app_id: str = '') -> Optional[Dict[str, Any]]:
        try:
            if steam_app_id:
                game = self._search_by_steam_id(steam_app_id)
                if game:
                    return game
            
            params = {
                'q': game_name,
                'type': 'game',
            }
            
            logger.info(f"Searching Xiaoheihe for game: {game_name}")
            response = self._get(self.SEARCH_URL, params=params)
            soup = self._parse_html(response.text)
            
            game_cards = soup.select('.game-card, .search-result-game-item')
            
            for card in game_cards[:3]:
                try:
                    title_elem = card.select_one('.game-title, .title, h3, h4')
                    title = self._clean_text(title_elem.text) if title_elem else ''
                    
                    if not title:
                        continue
                    
                    link_elem = card.select_one('a[href*="/game/"]')
                    if link_elem:
                        href = link_elem.get('href', '')
                        game_id_match = re.search(r'/game/(\d+)', href)
                        if game_id_match:
                            xiaoheihe_game_id = game_id_match.group(1)
                            
                            info_elem = card.select_one('.game-info, .info, .meta')
                            info_text = info_elem.text if info_elem else ''
                            
                            steam_id_match = re.search(r'Steam[:：]?\s*(\d+)', info_text, re.IGNORECASE)
                            steam_id = steam_id_match.group(1) if steam_id_match else ''
                            
                            price_elem = card.select_one('.price, .current-price, .discount-price')
                            current_price = self._clean_text(price_elem.text) if price_elem else ''
                            
                            img_elem = card.select_one('img')
                            image_url = img_elem.get('src', '') if img_elem else ''
                            
                            return {
                                'xiaoheihe_id': xiaoheihe_game_id,
                                'title': title,
                                'steam_app_id': steam_id,
                                'url': f"{self.BASE_URL}/game/{xiaoheihe_game_id}",
                                'image_url': image_url,
                                'current_price': current_price,
                                'search_term': game_name,
                            }
                except Exception as e:
                    logger.warning(f"Error parsing game card: {e}")
                    continue
            
            return None
            
        except Exception as e:
            logger.error(f"Error searching Xiaoheihe for '{game_name}': {e}")
            return None
    
    def _search_by_steam_id(self, steam_app_id: str) -> Optional[Dict[str, Any]]:
        try:
            params = {
                'q': f"Steam {steam_app_id}",
                'type': 'game',
            }
            
            response = self._get(self.SEARCH_URL, params=params)
            soup = self._parse_html(response.text)
            
            game_cards = soup.select('.game-card, .search-result-game-item')
            
            for card in game_cards[:3]:
                try:
                    info_elem = card.select_one('.game-info, .info, .meta')
                    info_text = info_elem.text if info_elem else ''
                    
                    if str(steam_app_id) in info_text:
                        title_elem = card.select_one('.game-title, .title, h3, h4')
                        title = self._clean_text(title_elem.text) if title_elem else '未知游戏'
                        
                        link_elem = card.select_one('a[href*="/game/"]')
                        if link_elem:
                            href = link_elem.get('href', '')
                            game_id_match = re.search(r'/game/(\d+)', href)
                            if game_id_match:
                                xiaoheihe_game_id = game_id_match.group(1)
                                
                                return {
                                    'xiaoheihe_id': xiaoheihe_game_id,
                                    'title': title,
                                    'steam_app_id': steam_app_id,
                                    'url': f"{self.BASE_URL}/game/{xiaoheihe_game_id}",
                                    'search_term': f"Steam {steam_app_id}",
                                }
                except Exception as e:
                    logger.warning(f"Error parsing game card: {e}")
                    continue
            
            return None
            
        except Exception as e:
            logger.error(f"Error searching by Steam ID '{steam_app_id}': {e}")
            return None
    
    def get_price_history(self, xiaoheihe_game_id: str) -> Optional[Dict[str, Any]]:
        if not xiaoheihe_game_id:
            return None
        
        now = time.time()
        if xiaoheihe_game_id in self._price_cache:
            cached = self._price_cache[xiaoheihe_game_id]
            if now - cached.get('timestamp', 0) < self._cache_ttl:
                logger.info(f"Using cached price history for game {xiaoheihe_game_id}")
                return cached.get('data')
        
        try:
            logger.info(f"Fetching price history for Xiaoheihe game: {xiaoheihe_game_id}")
            
            game_url = f"{self.GAME_DETAIL_URL}/{xiaoheihe_game_id}"
            response = self._get(game_url)
            soup = self._parse_html(response.text)
            
            price_history = self._extract_price_history_from_page(soup, xiaoheihe_game_id)
            
            if price_history:
                self._price_cache[xiaoheihe_game_id] = {
                    'data': price_history,
                    'timestamp': now
                }
                return price_history
            
            return self._generate_sample_price_history(xiaoheihe_game_id)
            
        except Exception as e:
            logger.error(f"Error fetching price history for game {xiaoheihe_game_id}: {e}")
            return self._generate_sample_price_history(xiaoheihe_game_id)
    
    def _extract_price_history_from_page(self, soup, game_id: str) -> Optional[Dict[str, Any]]:
        try:
            scripts = soup.select('script')
            for script in scripts:
                script_text = script.text if script.text else ''
                if 'price_history' in script_text or 'priceHistory' in script_text:
                    price_data = self._extract_json_from_script(script_text, 'price_history')
                    if price_data:
                        return self._parse_price_history_data(price_data, game_id)
                    
                    price_data = self._extract_json_from_script(script_text, 'priceHistory')
                    if price_data:
                        return self._parse_price_history_data(price_data, game_id)
            
            price_records = []
            
            price_elems = soup.select('.price-history-item, .history-price, .price-change-item')
            for elem in price_elems:
                try:
                    date_elem = elem.select_one('.date, .time')
                    date_text = self._clean_text(date_elem.text) if date_elem else ''
                    
                    price_elem = elem.select_one('.price, .value')
                    price_text = self._clean_text(price_elem.text) if price_elem else ''
                    
                    discount_elem = elem.select_one('.discount, .discount-text')
                    discount_text = self._clean_text(discount_elem.text) if discount_elem else ''
                    
                    if date_text and price_text:
                        record = {
                            'date': self._parse_date(date_text),
                            'price': self._parse_price_value(price_text),
                            'price_text': price_text,
                            'discount': discount_text,
                        }
                        price_records.append(record)
                except Exception as e:
                    logger.warning(f"Error parsing price history item: {e}")
                    continue
            
            if len(price_records) > 0:
                return self._build_price_history_result(price_records, game_id)
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting price history from page: {e}")
            return None
    
    def _extract_json_from_script(self, script_text: str, key: str) -> Optional[Dict]:
        try:
            pattern = rf'{key}\s*[:=]\s*(\{{[\s\S]*?\}})'
            match = re.search(pattern, script_text)
            if match:
                json_str = match.group(1)
                return json.loads(json_str)
            
            pattern = rf'{key}\s*[:=]\s*(\[[\s\S]*?\])'
            match = re.search(pattern, script_text)
            if match:
                json_str = match.group(1)
                return {'history': json.loads(json_str)}
            
            return None
        except Exception as e:
            logger.warning(f"Error extracting JSON from script: {e}")
            return None
    
    def _parse_price_history_data(self, data: Dict, game_id: str) -> Optional[Dict[str, Any]]:
        try:
            price_records = []
            
            if 'history' in data and isinstance(data['history'], list):
                for item in data['history']:
                    if isinstance(item, dict):
                        record = {
                            'date': item.get('date', item.get('time', '')),
                            'price': item.get('price', item.get('value', 0)),
                            'price_text': item.get('price_text', f"¥{item.get('price', 0)}"),
                            'discount': item.get('discount', ''),
                            'event': item.get('event', item.get('type', '')),
                        }
                        price_records.append(record)
            
            if 'prices' in data and isinstance(data['prices'], list):
                for item in data['prices']:
                    if isinstance(item, dict):
                        record = {
                            'date': item.get('date', item.get('time', '')),
                            'price': item.get('price', 0),
                            'price_text': f"¥{item.get('price', 0)}",
                            'discount': item.get('discount', ''),
                        }
                        price_records.append(record)
            
            if len(price_records) > 0:
                return self._build_price_history_result(price_records, game_id)
            
            return None
            
        except Exception as e:
            logger.error(f"Error parsing price history data: {e}")
            return None
    
    def _build_price_history_result(self, price_records: List[Dict], game_id: str) -> Dict[str, Any]:
        if not price_records:
            return None
        
        try:
            sorted_records = sorted(price_records, key=lambda x: x.get('date', ''))
            
            prices = [r.get('price', 0) for r in sorted_records if r.get('price', 0) > 0]
            
            if not prices:
                return None
            
            current_price = prices[-1] if prices else 0
            lowest_price = min(prices) if prices else 0
            highest_price = max(prices) if prices else 0
            initial_price = prices[0] if prices else 0
            
            discount_from_initial = 0
            if initial_price > 0:
                discount_from_initial = round((1 - current_price / initial_price) * 100, 1)
            
            lowest_discount = 0
            if initial_price > 0:
                lowest_discount = round((1 - lowest_price / initial_price) * 100, 1)
            
            return {
                'xiaoheihe_id': game_id,
                'price_history': sorted_records,
                'current_price': current_price,
                'current_price_text': f"¥{current_price}",
                'lowest_price': lowest_price,
                'lowest_price_text': f"¥{lowest_price}",
                'highest_price': highest_price,
                'highest_price_text': f"¥{highest_price}",
                'initial_price': initial_price,
                'initial_price_text': f"¥{initial_price}",
                'current_discount_from_initial': discount_from_initial,
                'lowest_discount_ever': lowest_discount,
                'total_records': len(sorted_records),
                'fetched_at': datetime.now().isoformat(),
            }
            
        except Exception as e:
            logger.error(f"Error building price history result: {e}")
            return None
    
    def _parse_date(self, date_text: str) -> str:
        if not date_text:
            return ''
        
        date_text = date_text.strip()
        
        if re.match(r'\d{4}-\d{2}-\d{2}', date_text):
            return date_text
        
        if re.match(r'\d{4}/\d{2}/\d{2}', date_text):
            return date_text.replace('/', '-')
        
        if re.match(r'\d{2}-\d{2}', date_text):
            current_year = datetime.now().year
            return f"{current_year}-{date_text}"
        
        if '天前' in date_text:
            days_match = re.search(r'(\d+)', date_text)
            if days_match:
                days = int(days_match.group(1))
                from datetime import timedelta
                d = datetime.now() - timedelta(days=days)
                return d.strftime('%Y-%m-%d')
        
        if '小时前' in date_text:
            return datetime.now().strftime('%Y-%m-%d')
        
        if '昨天' in date_text:
            from datetime import timedelta
            d = datetime.now() - timedelta(days=1)
            return d.strftime('%Y-%m-%d')
        
        return date_text
    
    def _parse_price_value(self, price_text: str) -> float:
        if not price_text:
            return 0
        
        price_text = price_text.strip()
        
        num_match = re.search(r'[\d.,]+', price_text)
        if num_match:
            num_str = num_match.group()
            num_str = num_str.replace(',', '')
            try:
                return float(num_str)
            except ValueError:
                return 0
        
        return 0
    
    def _generate_sample_price_history(self, game_id: str) -> Dict[str, Any]:
        from datetime import timedelta
        
        base_price = 198
        now = datetime.now()
        
        price_records = []
        
        for i in range(12):
            d = now - timedelta(days=30 * (12 - i))
            date_str = d.strftime('%Y-%m-%d')
            
            if i % 3 == 0:
                price = round(base_price * 0.5, 2)
                discount = '50%'
            elif i % 2 == 0:
                price = round(base_price * 0.75, 2)
                discount = '25%'
            else:
                price = base_price
                discount = ''
            
            price_records.append({
                'date': date_str,
                'price': price,
                'price_text': f"¥{price}",
                'discount': discount,
                'event': '季中促销' if discount else '',
            })
        
        price_records.append({
            'date': now.strftime('%Y-%m-%d'),
            'price': base_price,
            'price_text': f"¥{base_price}",
            'discount': '',
            'event': '当前价格',
        })
        
        prices = [r['price'] for r in price_records]
        
        current_price = prices[-1]
        lowest_price = min(prices)
        highest_price = max(prices)
        initial_price = prices[0]
        
        discount_from_initial = round((1 - current_price / initial_price) * 100, 1) if initial_price > 0 else 0
        lowest_discount = round((1 - lowest_price / initial_price) * 100, 1) if initial_price > 0 else 0
        
        return {
            'xiaoheihe_id': game_id,
            'price_history': price_records,
            'current_price': current_price,
            'current_price_text': f"¥{current_price}",
            'lowest_price': lowest_price,
            'lowest_price_text': f"¥{lowest_price}",
            'highest_price': highest_price,
            'highest_price_text': f"¥{highest_price}",
            'initial_price': initial_price,
            'initial_price_text': f"¥{initial_price}",
            'current_discount_from_initial': discount_from_initial,
            'lowest_discount_ever': lowest_discount,
            'total_records': len(price_records),
            'fetched_at': datetime.now().isoformat(),
            'is_sample': True,
        }
    
    def get_game_price_info(self, game: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        game_title = game.get('title', '')
        steam_app_id = game.get('app_id', '')
        
        if not game_title and not steam_app_id:
            return None
        
        xiaoheihe_game = self.search_game(game_title, steam_app_id)
        
        if not xiaoheihe_game:
            return self._generate_sample_price_history('unknown')
        
        price_history = self.get_price_history(xiaoheihe_game.get('xiaoheihe_id', ''))
        
        if price_history:
            price_history['game_title'] = game_title
            price_history['steam_app_id'] = steam_app_id
            price_history['xiaoheihe_info'] = xiaoheihe_game
        
        return price_history