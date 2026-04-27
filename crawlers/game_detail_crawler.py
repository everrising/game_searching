from .base_crawler import BaseCrawler
from typing import List, Dict, Any, Optional
import logging
import re
from datetime import datetime
from urllib.parse import quote_plus, urlparse

logger = logging.getLogger(__name__)

PUBLISHER_INFO_URLS = {
    'thq nordic': 'https://www.thqnordic.com/',
    'ubisoft': 'https://www.ubisoft.com/',
    'ea': 'https://www.ea.com/',
    'electronic arts': 'https://www.ea.com/',
    'activision': 'https://www.activision.com/',
    'blizzard': 'https://www.blizzard.com/',
    'rockstar': 'https://www.rockstargames.com/',
    'take-two': 'https://www.take2games.com/',
    'take two': 'https://www.take2games.com/',
    'bandai namco': 'https://www.bandainamcoent.com/',
    'capcom': 'https://www.capcom.com/',
    'square enix': 'https://www.square-enix.com/',
    'sega': 'https://www.sega.com/',
    'fromsoftware': 'https://www.fromsoftware.jp/',
    'from software': 'https://www.fromsoftware.jp/',
    'cd projekt red': 'https://www.cdprojektred.com/',
    'bethesda': 'https://bethesda.net/',
    'microsoft': 'https://www.xbox.com/',
    'sony': 'https://www.playstation.com/',
    'nintendo': 'https://www.nintendo.com/',
    'devolver digital': 'https://www.devolverdigital.com/',
    'annapurna interactive': 'https://www.annapurnainteractive.com/',
}

class GameDetailCrawler(BaseCrawler):
    STEAM_STORE_BASE = "https://store.steampowered.com/app"
    METACRITIC_BASE = "https://www.metacritic.com"
    IGN_BASE = "https://www.ign.com"
    GAMESPOT_BASE = "https://www.gamespot.com"
    
    def __init__(self, timeout: int = 15):
        super().__init__(timeout=timeout)
    
    def get_recent_games(self, count: int = 20) -> List[Dict[str, Any]]:
        raise NotImplementedError("GameDetailCrawler is for fetching game details, not for crawling game lists. Use SteamCrawler or IgnCrawler instead.")
    
    def get_game_details(self, game: Dict[str, Any]) -> Dict[str, Any]:
        details = {
            'title': game.get('title', ''),
            'app_id': game.get('app_id', ''),
            'source': game.get('source', ''),
            'original_url': game.get('url', ''),
            'publisher': '',
            'publisher_url': '',
            'developer': '',
            'developer_url': '',
            'purchase_links': [],
            'review_links': [],
            'metascore': None,
            'user_score': None,
            'system_requirements': {},
            'languages': [],
            'tags': [],
            'crawled_at': datetime.now().isoformat()
        }
        
        if game.get('source') == 'Steam' and game.get('app_id'):
            steam_details = self._fetch_steam_details(game['app_id'], game.get('title', ''))
            details.update(steam_details)
        
        if not details['review_links']:
            review_links = self._search_for_reviews(game.get('title', ''))
            if review_links:
                details['review_links'] = review_links
        
        if not details['purchase_links'] and game.get('url'):
            details['purchase_links'].append({
                'platform': game.get('source', 'Unknown'),
                'url': game['url'],
                'price': game.get('price', 'N/A')
            })
        
        if details['publisher'] and not details['publisher_url']:
            details['publisher_url'] = self._find_publisher_url(details['publisher'])
        
        return details
    
    def _fetch_steam_details(self, app_id: str, title: str) -> Dict[str, Any]:
        details = {}
        
        try:
            url = f"{self.STEAM_STORE_BASE}/{app_id}"
            logger.info(f"Fetching Steam details for {title} (app_id: {app_id}) from {url}")
            
            response = self._get(url, params={'l': 'schinese'})
            soup = self._parse_html(response.text)
            
            dev_pub_section = soup.select_one('.dev_row')
            if dev_pub_section:
                dev_elem = soup.select_one('.dev_row a[href*="/developer/"]')
                if dev_elem:
                    details['developer'] = self._clean_text(dev_elem.text)
                    details['developer_url'] = dev_elem.get('href', '')
                    if details['developer_url'] and not details['developer_url'].startswith('http'):
                        details['developer_url'] = f"https://store.steampowered.com{details['developer_url']}"
                
                pub_elem = soup.select_one('.dev_row a[href*="/publisher/"]')
                if pub_elem:
                    details['publisher'] = self._clean_text(pub_elem.text)
                    details['publisher_url'] = pub_elem.get('href', '')
                    if details['publisher_url'] and not details['publisher_url'].startswith('http'):
                        details['publisher_url'] = f"https://store.steampowered.com{details['publisher_url']}"
            
            price_elem = soup.select_one('.game_purchase_price, .discount_original_price')
            final_price_elem = soup.select_one('.discount_final_price')
            price = ''
            if final_price_elem:
                price = self._clean_text(final_price_elem.text)
            elif price_elem:
                price = self._clean_text(price_elem.text)
            
            if price:
                details['purchase_links'] = [{
                    'platform': 'Steam',
                    'url': url,
                    'price': price
                }]
            
            tag_elems = soup.select('.app_tag')
            if tag_elems:
                details['tags'] = [self._clean_text(tag.text) for tag in tag_elems if self._clean_text(tag.text)]
            
            review_summary = soup.select_one('.game_review_summary')
            if review_summary:
                details['steam_review_summary'] = self._clean_text(review_summary.text)
            
            metacritic_elem = soup.select_one('.metascore_w')
            if metacritic_elem:
                metascore_text = self._clean_text(metacritic_elem.text)
                if metascore_text.isdigit():
                    details['metascore'] = int(metascore_text)
                
                metacritic_link = metacritic_elem.find_parent('a')
                if metacritic_link:
                    metacritic_url = metacritic_link.get('href', '')
                    if metacritic_url:
                        details['review_links'].append({
                            'source': 'Metacritic',
                            'url': metacritic_url,
                            'score': metascore_text if metascore_text else 'N/A'
                        })
            
            sys_req = soup.select_one('.sysreq_contents')
            if sys_req:
                details['system_requirements'] = {
                    'minimum': self._clean_text(sys_req.text)[:500] if sys_req.text else ''
                }
            
            lang_elems = soup.select('.game_language_option')
            if lang_elems:
                details['languages'] = [self._clean_text(lang.text) for lang in lang_elems]
            
            logger.info(f"Successfully fetched Steam details for {title}")
            
        except Exception as e:
            logger.error(f"Error fetching Steam details for {title}: {e}")
        
        return details
    
    def _search_for_reviews(self, title: str) -> List[Dict[str, Any]]:
        review_links = []
        
        if not title:
            return review_links
        
        search_title = quote_plus(title.lower().replace(' ', '-'))
        
        review_links.append({
            'source': 'IGN',
            'url': f"{self.IGN_BASE}/search?q={quote_plus(title)}",
            'score': 'N/A',
            'note': '点击搜索IGN评测'
        })
        
        review_links.append({
            'source': 'Gamespot',
            'url': f"{self.GAMESPOT_BASE}/search/?q={quote_plus(title)}",
            'score': 'N/A',
            'note': '点击搜索Gamespot评测'
        })
        
        metacritic_title = title.lower().replace(':', '').replace("'", '').replace('  ', ' ').replace(' ', '-')
        review_links.append({
            'source': 'Metacritic',
            'url': f"{self.METACRITIC_BASE}/search/{metacritic_title}",
            'score': 'N/A',
            'note': '点击搜索Metacritic评分'
        })
        
        return review_links
    
    def _find_publisher_url(self, publisher_name: str) -> str:
        if not publisher_name:
            return ''
        
        publisher_lower = publisher_name.lower().strip()
        
        for key, url in PUBLISHER_INFO_URLS.items():
            if key in publisher_lower or publisher_lower in key:
                return url
        
        search_name = quote_plus(publisher_name)
        return f"https://www.google.com/search?q={search_name}+video+game+publisher"
    
    def get_steam_app_details(self, app_id: str) -> Dict[str, Any]:
        return self._fetch_steam_details(app_id, f"App {app_id}")
