from flask import Flask, render_template, request, jsonify
from crawlers.steam_crawler import SteamCrawler
from crawlers.ign_crawler import IgnCrawler
from crawlers.game_detail_crawler import GameDetailCrawler
from crawlers.image_search_crawler import ImageSearchCrawler
from crawlers.xiaoheihe_crawler import XiaoheiheCrawler
from llm.generator import GameDescriptionGenerator
from graph_builder import game_graph, classic_game_graph
import settings
from utils.security import setup_secure_logging
import logging
import hashlib
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any, Tuple
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

setup_secure_logging()

app = Flask(__name__)
app.config['SECRET_KEY'] = settings.SECRET_KEY
app.config['DEBUG'] = settings.DEBUG

settings.print_config_summary()

steam_crawler = SteamCrawler(timeout=settings.CRAWLER_TIMEOUT)
ign_crawler = IgnCrawler(timeout=settings.CRAWLER_TIMEOUT)
detail_crawler = GameDetailCrawler(timeout=settings.CRAWLER_TIMEOUT)
image_search_crawler = ImageSearchCrawler(timeout=settings.CRAWLER_TIMEOUT)
xiaoheihe_crawler = XiaoheiheCrawler(timeout=settings.CRAWLER_TIMEOUT)
llm_generator = GameDescriptionGenerator()

KEYWORD_SYNONYMS = {
    '动作': ['动作', 'act', 'action', '战斗', '打击', '格斗', '打斗', '战士', '刺客', '忍者'],
    '冒险': ['冒险', 'adventure', '探险', '探索', 'journey', 'quest', '旅程'],
    '角色扮演': ['角色扮演', 'rpg', 'role', '养成', '幻想', 'fantasy', '史诗', '英雄', '角色'],
    '开放世界': ['开放世界', 'open world', '沙盒', 'sandbox', '自由', '无缝', '广阔', '大世界'],
    '恐怖': ['恐怖', 'horror', '惊悚', 'scary', '生存', 'survival', '丧尸', '僵尸', '幽灵', '鬼', '吓人'],
    '策略': ['策略', '战棋', '战略', 'strategy', '战术', '塔防', 'defense', '计谋', '回合制'],
    '射击': ['射击', 'shooter', 'fps', 'tps', '枪战', '打枪', '狙击', '枪', '第一人称'],
    '休闲': ['休闲', 'casual', '放松', '轻松', '放置', 'idle', '益智', '拼图', '解压'],
    '模拟': ['模拟', 'sim', '经营', '建造', 'city', '农场', '工厂', '生活', '养成'],
    '多人': ['多人', 'multiplayer', '联机', '合作', 'coop', '对战', '竞技', '组队', '朋友'],
}

def expand_keywords(keywords: List[str]) -> List[str]:
    expanded = set(keywords)
    for keyword in keywords:
        keyword_lower = keyword.lower()
        for category, synonyms in KEYWORD_SYNONYMS.items():
            if keyword_lower in [s.lower() for s in synonyms]:
                for s in synonyms:
                    expanded.add(s.lower())
    return list(expanded)

def infer_game_genre_from_title(title: str) -> List[str]:
    inferred = set()
    title_lower = title.lower()
    
    for genre, keywords in settings.TITLE_GENRE_KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in title_lower:
                inferred.add(genre)
                break
    
    return list(inferred)

class GameCache:
    def __init__(self, ttl_seconds: int = 300):
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._ttl = ttl_seconds
        self._lock = threading.Lock()
    
    def get(self, key: str) -> Any:
        with self._lock:
            if key in self._cache:
                cached = self._cache[key]
                if (datetime.now() - cached['timestamp']).total_seconds() < self._ttl:
                    return cached['data']
                else:
                    del self._cache[key]
        return None
    
    def set(self, key: str, data: Any):
        with self._lock:
            self._cache[key] = {
                'data': data,
                'timestamp': datetime.now()
            }
    
    def get_or_compute(self, key: str, compute_func, *args, **kwargs) -> Any:
        result = self.get(key)
        if result is not None:
            return result
        result = compute_func(*args, **kwargs)
        self.set(key, result)
        return result

game_cache = GameCache(ttl_seconds=300)
description_cache = GameCache(ttl_seconds=600)

def _generate_description_cache_key(game: Dict[str, Any], user_input: str = "") -> str:
    title = game.get('title', '')
    app_id = game.get('app_id', '')
    genres = ','.join(game.get('genres', []))
    key_content = f"{title}|{app_id}|{genres}|{user_input}"
    return hashlib.md5(key_content.encode('utf-8')).hexdigest()

def _generate_single_description(game: Dict[str, Any], user_input: str) -> Tuple[Dict[str, Any], str, Dict[str, Any]]:
    cache_key = _generate_description_cache_key(game, user_input)
    
    cached = description_cache.get(cache_key)
    if cached:
        logger.debug(f"Using cached description for: {game.get('title')}")
        if isinstance(cached, tuple) and len(cached) == 2:
            markdown_desc, structured = cached
            return (game, markdown_desc, structured)
        return (game, cached, {})
    
    try:
        structured = llm_generator.generate_structured_description(game, user_input)
        markdown_desc = llm_generator.structured_to_markdown(structured)
        description_cache.set(cache_key, (markdown_desc, structured))
        return (game, markdown_desc, structured)
    except Exception as e:
        logger.error(f"Error generating structured description for {game.get('title')}: {e}")
        try:
            description = llm_generator.generate_description(game, user_input)
            return (game, description, {})
        except Exception as e2:
            logger.error(f"Error generating fallback description for {game.get('title')}: {e2}")
            fallback = f"**{game.get('title')}**\n\n{game.get('description', '暂无详细描述')}"
            return (game, fallback, {})

def _generate_descriptions_parallel(games: List[Dict[str, Any]], user_input: str, max_workers: int = 3) -> List[Dict[str, Any]]:
    if not games:
        return []
    
    results = []
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_game = {
            executor.submit(_generate_single_description, game, user_input): game 
            for game in games
        }
        
        for future in as_completed(future_to_game):
            try:
                game, description, structured = future.result()
                results.append({
                    'game': game,
                    'description': description,
                    'structured': structured
                })
            except Exception as e:
                game = future_to_game[future]
                logger.error(f"Error in parallel description generation for {game.get('title')}: {e}")
                results.append({
                    'game': game,
                    'description': f"**{game.get('title')}**\n\n{game.get('description', '暂无详细描述')}",
                    'structured': {}
                })
    
    original_order = {game['title']: i for i, game in enumerate(games)}
    results.sort(key=lambda x: original_order.get(x['game'].get('title', ''), 999))
    
    return results

def _fetch_game_image_parallel(game: Dict[str, Any]) -> Dict[str, Any]:
    if game.get('capsule_image'):
        return game
    
    try:
        image_result = image_search_crawler.get_game_images(
            game['title'], 
            game.get('genres', [])
        )
        if image_result.get('capsule_image'):
            game['capsule_image'] = image_result['capsule_image']
            game['image_url'] = image_result['image_url']
            if image_result.get('source'):
                game['image_source'] = image_result['source']
            if image_result.get('app_id') and image_result['app_id'] != game.get('app_id'):
                if 'steam_' not in game['app_id']:
                    game['original_app_id'] = game['app_id']
                    game['app_id'] = image_result['app_id']
            if image_result.get('url') and not game.get('url'):
                game['url'] = image_result['url']
            logger.info(f"Found cover image for '{game['title']}' from {image_result.get('source', 'unknown')}")
    except Exception as e:
        logger.warning(f"Failed to get image for '{game['title']}': {e}")
    
    return game

def _fetch_images_parallel(games: List[Dict[str, Any]], max_workers: int = 2) -> List[Dict[str, Any]]:
    games_needing_images = [g for g in games if not g.get('capsule_image')]
    if not games_needing_images:
        return games
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(_fetch_game_image_parallel, games_needing_images))
    
    title_to_result = {g['title']: g for g in results}
    final_games = []
    for game in games:
        if game['title'] in title_to_result:
            final_games.append(title_to_result[game['title']])
        else:
            final_games.append(game)
    
    return final_games

def fetch_classic_games(search_keywords: List[str] = None, preferred_genres: List[str] = None, count: int = 10) -> List[Dict[str, Any]]:
    search_keywords = search_keywords or []
    preferred_genres = preferred_genres or []
    
    all_terms = search_keywords + preferred_genres
    
    classic_games = ign_crawler.get_top_classic_games(genres=all_terms, count=count)
    
    for game in classic_games:
        if 'source' not in game:
            game['source'] = 'IGN经典'
        if 'app_id' not in game:
            game['app_id'] = f"ign_{game['title'].replace(' ', '_').lower()}"
        if 'capsule_image' not in game:
            game['capsule_image'] = ''
        if 'image_url' not in game:
            game['image_url'] = ''
        if 'review' not in game:
            game['review'] = ''
        if 'price' not in game:
            game['price'] = 'N/A'
        if 'inferred_genres' not in game:
            game['inferred_genres'] = False
        if 'ign_score' not in game and 'score' in game:
            game['ign_score'] = game['score']
    
    classic_games = _fetch_images_parallel(classic_games, max_workers=2)
    
    classic_game_graph.add_games(classic_games)
    logger.info(f"Added {len(classic_games)} classic games to classic game graph")
    
    return classic_games

def fetch_games_from_sources(search_keywords: List[str] = None, preferred_genres: List[str] = None) -> Dict[str, Any]:
    search_keywords = search_keywords or []
    preferred_genres = preferred_genres or []
    
    cache_key = 'recent_games'
    if search_keywords or preferred_genres:
        cache_key = f"search_{'_'.join(search_keywords)}_{'_'.join(preferred_genres)}"
    
    cached = game_cache.get(cache_key)
    if cached:
        logger.info(f"Using cached games ({len(cached.get('games', []))} games)")
        return cached
    
    games = []
    source_counts = {
        'steam': 0,
        'ign': 0
    }
    seen_app_ids = set()
    
    search_terms = []
    if search_keywords:
        search_terms.extend(search_keywords)
    if preferred_genres:
        search_terms.extend(preferred_genres)
    
    if settings.STEAM_ENABLED:
        try:
            if search_terms:
                steam_games = steam_crawler.search_games(search_terms, count=settings.MAX_GAMES_PER_SOURCE)
            else:
                steam_games = steam_crawler.get_recent_games(count=settings.MAX_GAMES_PER_SOURCE)
            
            for game in steam_games:
                app_id = game.get('app_id', '')
                if app_id and app_id not in seen_app_ids:
                    seen_app_ids.add(app_id)
                    games.append(game)
            
            source_counts['steam'] = len(steam_games)
            logger.info(f"Fetched {len(steam_games)} games from Steam")
        except Exception as e:
            logger.warning(f"Steam crawler error: {e}")
    
    if settings.IGN_ENABLED:
        try:
            ign_games = ign_crawler.get_recent_games(count=settings.MAX_GAMES_PER_SOURCE)
            source_counts['ign'] = len(ign_games)
            games.extend(ign_games)
            logger.info(f"Fetched {len(ign_games)} games from IGN")
        except Exception as e:
            logger.warning(f"IGN crawler error: {e}")
    
    if search_terms:
        try:
            extra_games = steam_crawler.get_recent_games(count=settings.MAX_GAMES_PER_SOURCE // 2)
            for game in extra_games:
                app_id = game.get('app_id', '')
                if app_id and app_id not in seen_app_ids:
                    seen_app_ids.add(app_id)
                    games.append(game)
            logger.info(f"Added {len(extra_games)} additional popular games for variety")
        except Exception as e:
            logger.warning(f"Error fetching extra games: {e}")
    
    games.sort(key=lambda x: x.get('release_date', ''), reverse=True)
    
    game_graph.add_games(games)
    logger.info(f"Added {len(games)} games to game graph")
    
    result = {
        'games': games,
        'source_counts': source_counts,
        'total': len(games),
        'search_terms_used': search_terms
    }
    
    game_cache.set(cache_key, result)
    return result

def calculate_match_score(
    game: Dict[str, Any],
    search_keywords: List[str],
    preferred_genres: List[str],
    expanded_keywords: List[str]
) -> float:
    score = 0.0
    exact_match_bonus = 15.0
    partial_match_bonus = 8.0
    title_match_bonus = 5.0
    
    game_title = game.get('title', '').lower()
    game_description = game.get('description', '').lower()
    game_genres = [g.lower() for g in game.get('genres', [])]
    game_review = game.get('review', '').lower()
    search_keyword = game.get('search_keyword', '').lower()
    
    if search_keyword and search_keyword != 'recent':
        for keyword in search_keywords:
            if keyword.lower() in search_keyword or search_keyword in keyword.lower():
                score += 25.0
                logger.debug(f"Direct Steam search match for '{keyword}': +25.0")
        
        for pref_genre in preferred_genres:
            if pref_genre.lower() in search_keyword or search_keyword in pref_genre.lower():
                score += 20.0
                logger.debug(f"Direct Steam search match for genre '{pref_genre}': +20.0")
    
    if not game_genres:
        inferred = infer_game_genre_from_title(game.get('title', ''))
        if inferred:
            game_genres = [g.lower() for g in inferred]
            game['inferred_genres'] = True
            game['genres'] = inferred
    
    all_game_text = f"{game_title} {game_description} {' '.join(game_genres)}"
    
    for keyword in search_keywords:
        keyword_lower = keyword.lower()
        
        if keyword_lower == game_title:
            score += exact_match_bonus
            logger.debug(f"Exact title match for '{keyword}': +{exact_match_bonus}")
        elif keyword_lower in game_title:
            score += title_match_bonus
            logger.debug(f"Title contains '{keyword}': +{title_match_bonus}")
        
        if keyword_lower in game_description:
            score += partial_match_bonus * 0.5
            logger.debug(f"Description contains '{keyword}': +{partial_match_bonus * 0.5}")
        
        for game_genre in game_genres:
            if keyword_lower == game_genre:
                score += exact_match_bonus
                logger.debug(f"Exact genre match '{keyword}': +{exact_match_bonus}")
            elif keyword_lower in game_genre:
                score += partial_match_bonus
                logger.debug(f"Genre contains '{keyword}': +{partial_match_bonus}")
            elif game_genre in keyword_lower:
                score += partial_match_bonus * 0.7
                logger.debug(f"Keyword contains genre '{game_genre}': +{partial_match_bonus * 0.7}")
    
    for keyword in expanded_keywords:
        keyword_lower = keyword.lower()
        
        if keyword_lower in game_title:
            score += 2.0
        
        if keyword_lower in game_description:
            score += 1.0
        
        for game_genre in game_genres:
            if keyword_lower in game_genre or game_genre in keyword_lower:
                score += 1.5
    
    for pref_genre in preferred_genres:
        pref_genre_lower = pref_genre.lower()
        
        for game_genre in game_genres:
            if pref_genre_lower == game_genre:
                score += exact_match_bonus
            elif pref_genre_lower in game_genre or game_genre in pref_genre_lower:
                score += partial_match_bonus
        
        for category, synonyms in KEYWORD_SYNONYMS.items():
            if pref_genre_lower in [s.lower() for s in synonyms] or pref_genre_lower == category.lower():
                for game_genre in game_genres:
                    if any(s.lower() in game_genre for s in synonyms):
                        score += partial_match_bonus * 0.5
                        break
    
    if '好评如潮' in game_review or 'overwhelmingly positive' in game_review:
        score += 3.0
    elif '特别好评' in game_review or 'very positive' in game_review:
        score += 2.0
    elif '好评' in game_review or 'positive' in game_review:
        score += 1.0
    
    if '免费' in game.get('price', '').lower():
        score += 0.5
    
    return score

def filter_and_rank_games(
    games: List[Dict[str, Any]],
    search_keywords: List[str],
    preferred_genres: List[str]
) -> List[Dict[str, Any]]:
    if not games:
        return []
    
    has_search_criteria = bool(search_keywords or preferred_genres)
    
    expanded_keywords = expand_keywords(search_keywords)
    logger.info(f"Expanded keywords: {search_keywords} -> {expanded_keywords}")
    
    scored_games = []
    for game in games:
        score = calculate_match_score(game, search_keywords, preferred_genres, expanded_keywords)
        game_copy = game.copy()
        game_copy['match_score'] = score
        scored_games.append(game_copy)
    
    if has_search_criteria:
        scored_with_score = [g for g in scored_games if g['match_score'] > 0]
        scored_with_score.sort(key=lambda x: (x['match_score'], x.get('release_date', '')), reverse=True)
        
        scored_without_score = [g for g in scored_games if g['match_score'] == 0]
        scored_without_score.sort(key=lambda x: x.get('release_date', ''), reverse=True)
        
        if scored_with_score:
            logger.info(f"Found {len(scored_with_score)} games with score > 0, {len(scored_without_score)} with score = 0")
            result = scored_with_score + scored_without_score[:5]
        else:
            logger.info("No games matched criteria, returning popular games as fallback")
            result = scored_without_score
    else:
        scored_games.sort(key=lambda x: x.get('release_date', ''), reverse=True)
        result = scored_games
    
    return result[:settings.MAX_RECOMMENDATIONS * 2]

@app.route('/')
def index():
    return render_template('index.html', genres=settings.GAME_GENRES)

@app.route('/api/config', methods=['GET'])
def get_config():
    return jsonify({
        'success': True,
        'config': {
            'llm_provider': settings.LLM_CONFIG['name'],
            'model': settings.LLM_CONFIG['model'],
            'max_recommendations': settings.MAX_RECOMMENDATIONS,
            'game_genres': settings.GAME_GENRES,
        }
    })

@app.route('/api/games/recent', methods=['GET'])
def get_recent_games():
    try:
        source = request.args.get('source', 'all')
        games = []
        
        if source in ['all', 'steam'] and settings.STEAM_ENABLED:
            steam_games = steam_crawler.get_recent_games()
            games.extend(steam_games)
        
        if source in ['all', 'ign'] and settings.IGN_ENABLED:
            ign_games = ign_crawler.get_recent_games()
            games.extend(ign_games)
        
        games.sort(key=lambda x: x.get('release_date', ''), reverse=True)
        
        return jsonify({
            'success': True,
            'count': len(games),
            'games': games
        })
    except Exception as e:
        logger.error(f"Error fetching recent games: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/games/recommend', methods=['POST'])
def recommend_games():
    try:
        data = request.get_json() or {}
        user_input = data.get('input', '').strip()
        preferred_genres = data.get('genres', [])
        
        search_keywords = [k.strip() for k in user_input.split() if k.strip()] if user_input else []
        
        logger.info(f"Recommendation request - keywords: {search_keywords}, genres: {preferred_genres}")
        
        if not search_keywords and not preferred_genres:
            return jsonify({
                'success': False,
                'error': '请提供搜索关键词或选择游戏类型'
            }), 400
        
        games_data = fetch_games_from_sources(search_keywords, preferred_genres)
        recent_games = games_data.get('games', [])
        source_counts = games_data.get('source_counts', {})
        
        classic_games = fetch_classic_games(search_keywords, preferred_genres, count=10)
        
        if not recent_games and not classic_games:
            return jsonify({
                'success': True,
                'count': 0,
                'games': [],
                'message': '暂时无法获取游戏数据，请稍后再试'
            })
        
        recommended_games = filter_and_rank_games(recent_games, search_keywords, preferred_genres)
        ranked_classic_games = filter_and_rank_games(classic_games, search_keywords, preferred_genres)
        
        if not recommended_games and not ranked_classic_games:
            return jsonify({
                'success': True,
                'count': 0,
                'games': [],
                'message': '未找到匹配的游戏，请尝试其他关键词'
            })
        
        logger.info(f"Selected top {min(len(recommended_games), settings.MAX_RECOMMENDATIONS)} recent games for recommendation")
        
        for i, game in enumerate(recommended_games[:settings.MAX_RECOMMENDATIONS]):
            logger.info(f"  #{i+1}: {game.get('title')} (match_score: {game.get('match_score', 0)}, genres: {game.get('genres', [])})")
        
        logger.info(f"Selected top {len(ranked_classic_games)} classic games for recommendation")
        for i, game in enumerate(ranked_classic_games[:10]):
            logger.info(f"  Classic #{i+1}: {game.get('title')} (match_score: {game.get('match_score', 0)}, ign_score: {game.get('ign_score', game.get('score', 'N/A'))}, genres: {game.get('genres', [])})")
        
        logger.info("Generating descriptions in parallel for recent games...")
        generated_descriptions = _generate_descriptions_parallel(
            recommended_games[:settings.MAX_RECOMMENDATIONS], 
            user_input,
            max_workers=3
        )
        
        logger.info("Generating descriptions in parallel for classic games...")
        classic_descriptions = _generate_descriptions_parallel(
            ranked_classic_games[:10], 
            user_input,
            max_workers=3
        )
        
        return jsonify({
            'success': True,
            'count': len(generated_descriptions),
            'recommendations': generated_descriptions,
            'classic_recommendations': classic_descriptions,
            'search_criteria': {
                'keywords': search_keywords,
                'expanded_keywords': expand_keywords(search_keywords),
                'genres': preferred_genres
            },
            'total_games_analyzed': len(recent_games),
            'total_classic_games': len(classic_games),
            'source_stats': {
                'steam': source_counts.get('steam', 0),
                'ign': source_counts.get('ign', 0)
            }
        })
    except Exception as e:
        logger.error(f"Error in recommendation: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'success': True,
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'llm_provider': settings.LLM_CONFIG['name']
    })

@app.route('/api/games/detail', methods=['POST'])
def get_game_detail():
    try:
        data = request.get_json() or {}
        game = data.get('game', {})
        
        if not game:
            return jsonify({
                'success': False,
                'error': '缺少游戏信息'
            }), 400
        
        logger.info(f"Fetching details for game: {game.get('title', 'Unknown')}")
        
        details = detail_crawler.get_game_details(game)
        
        return jsonify({
            'success': True,
            'details': details
        })
        
    except Exception as e:
        logger.error(f"Error fetching game details: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/games/<app_id>/detail', methods=['GET'])
def get_steam_game_detail(app_id):
    try:
        logger.info(f"Fetching Steam details for app_id: {app_id}")
        
        details = detail_crawler.get_steam_app_details(app_id)
        
        return jsonify({
            'success': True,
            'details': details
        })
        
    except Exception as e:
        logger.error(f"Error fetching Steam game details: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph', methods=['GET'])
def get_game_graph():
    try:
        graph_data = game_graph.get_graph_data()
        
        return jsonify({
            'success': True,
            'data': graph_data
        })
    except Exception as e:
        logger.error(f"Error fetching game graph: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph/games', methods=['GET'])
def get_all_graph_games():
    try:
        games = game_graph.get_all_games()
        
        return jsonify({
            'success': True,
            'count': len(games),
            'games': games
        })
    except Exception as e:
        logger.error(f"Error fetching graph games: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph/genres', methods=['GET'])
def get_graph_genres():
    try:
        genres = game_graph.get_all_genres()
        distribution = game_graph.get_genre_distribution()
        
        return jsonify({
            'success': True,
            'count': len(genres),
            'genres': genres,
            'distribution': distribution
        })
    except Exception as e:
        logger.error(f"Error fetching graph genres: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph/genre/<genre>', methods=['GET'])
def get_games_by_genre(genre):
    try:
        games = game_graph.get_games_by_genre(genre)
        
        return jsonify({
            'success': True,
            'genre': genre,
            'count': len(games),
            'games': games
        })
    except Exception as e:
        logger.error(f"Error fetching games by genre: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph/refresh', methods=['POST'])
def refresh_graph():
    try:
        logger.info("Refreshing game graph with recent games...")
        
        games = []
        
        search_terms = [
            '',
            '动作',
            '冒险',
            '角色扮演',
            '策略',
            '射击',
            '模拟',
            '休闲',
            '独立游戏',
            '多人',
            '开放世界',
            '生存',
            '恐怖',
            '竞速',
            '解谜',
            '体育',
            '卡牌',
            '格斗',
            '像素',
            '回合制',
            '沙盒',
            '合作',
            '竞技',
            'RPG',
            'FPS',
            'MOBA'
        ]
        
        if settings.STEAM_ENABLED:
            try:
                for term in search_terms[:8]:
                    try:
                        steam_games = steam_crawler.search_games(query=term, count=30)
                        if steam_games:
                            games.extend(steam_games)
                            logger.info(f"Fetched {len(steam_games)} Steam games for term: {term or 'popular'}")
                    except Exception as e:
                        logger.warning(f"Error fetching Steam games for term '{term}': {e}")
                        continue
            except Exception as e:
                logger.warning(f"Steam crawler error during refresh: {e}")
        
        if settings.IGN_ENABLED:
            try:
                for term in search_terms[:5]:
                    try:
                        ign_games = ign_crawler.search_games(query=term, count=20)
                        if ign_games:
                            games.extend(ign_games)
                            logger.info(f"Fetched {len(ign_games)} IGN games for term: {term or 'popular'}")
                    except Exception as e:
                        logger.warning(f"Error fetching IGN games for term '{term}': {e}")
                        continue
            except Exception as e:
                logger.warning(f"IGN crawler error during refresh: {e}")
        
        seen_titles = set()
        unique_games = []
        for game in games:
            title = game.get('title', '')
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_games.append(game)
        
        added_count = game_graph.add_games(unique_games)
        
        graph_data = game_graph.get_graph_data()
        
        return jsonify({
            'success': True,
            'message': f'Successfully refreshed graph. Added {added_count} unique games (from {len(games)} total fetched).',
            'stats': graph_data.get('stats', {})
        })
    except Exception as e:
        logger.error(f"Error refreshing graph: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph/classic', methods=['GET'])
def get_classic_game_graph():
    try:
        graph_data = classic_game_graph.get_graph_data()
        
        return jsonify({
            'success': True,
            'data': graph_data
        })
    except Exception as e:
        logger.error(f"Error fetching classic game graph: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph/classic/games', methods=['GET'])
def get_all_classic_graph_games():
    try:
        games = classic_game_graph.get_all_games()
        
        return jsonify({
            'success': True,
            'count': len(games),
            'games': games
        })
    except Exception as e:
        logger.error(f"Error fetching classic graph games: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph/classic/genres', methods=['GET'])
def get_classic_graph_genres():
    try:
        genres = classic_game_graph.get_all_genres()
        distribution = classic_game_graph.get_genre_distribution()
        
        return jsonify({
            'success': True,
            'count': len(genres),
            'genres': genres,
            'distribution': distribution
        })
    except Exception as e:
        logger.error(f"Error fetching classic graph genres: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph/classic/genre/<genre>', methods=['GET'])
def get_classic_games_by_genre(genre):
    try:
        games = classic_game_graph.get_games_by_genre(genre)
        
        return jsonify({
            'success': True,
            'genre': genre,
            'count': len(games),
            'games': games
        })
    except Exception as e:
        logger.error(f"Error fetching classic games by genre: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph/classic/refresh', methods=['POST'])
def refresh_classic_graph():
    try:
        logger.info("Refreshing classic game graph...")
        
        games = []
        
        all_genres = [
            '动作', '冒险', '角色扮演', '开放世界', '恐怖', 
            '策略', '射击', '休闲', '模拟', '多人'
        ]
        
        for genre in all_genres:
            try:
                genre_games = ign_crawler.get_top_classic_games(genres=[genre], count=10)
                if genre_games:
                    games.extend(genre_games)
                    logger.info(f"Fetched {len(genre_games)} classic games for genre: {genre}")
            except Exception as e:
                logger.warning(f"Error fetching classic games for genre '{genre}': {e}")
                continue
        
        seen_titles = set()
        unique_games = []
        for game in games:
            title = game.get('title', '')
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_games.append(game)
        
        added_count = classic_game_graph.add_games(unique_games)
        
        graph_data = classic_game_graph.get_graph_data()
        
        return jsonify({
            'success': True,
            'message': f'Successfully refreshed classic graph. Added {added_count} unique games (from {len(games)} total fetched).',
            'stats': graph_data.get('stats', {})
        })
    except Exception as e:
        logger.error(f"Error refreshing classic graph: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph/summary', methods=['GET'])
def get_graph_summary():
    try:
        graph_data = game_graph.get_graph_data()
        
        game_count = graph_data.get('stats', {}).get('game_count', 0)
        if game_count == 0:
            return jsonify({
                'success': False,
                'error': '云图中暂无游戏数据，请先刷新云图或搜索游戏'
            }), 400
        
        summary = llm_generator.generate_graph_summary(graph_data, is_classic=False)
        
        return jsonify({
            'success': True,
            'summary': summary,
            'stats': graph_data.get('stats', {})
        })
    except Exception as e:
        logger.error(f"Error generating graph summary: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/graph/classic/summary', methods=['GET'])
def get_classic_graph_summary():
    try:
        graph_data = classic_game_graph.get_graph_data()
        
        game_count = graph_data.get('stats', {}).get('game_count', 0)
        if game_count == 0:
            return jsonify({
                'success': False,
                'error': '经典游戏云图中暂无数据，请先刷新经典云图'
            }), 400
        
        summary = llm_generator.generate_graph_summary(graph_data, is_classic=True)
        
        return jsonify({
            'success': True,
            'summary': summary,
            'stats': graph_data.get('stats', {})
        })
    except Exception as e:
        logger.error(f"Error generating classic graph summary: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/games/price-history', methods=['POST'])
def get_game_price_history():
    try:
        data = request.get_json() or {}
        game = data.get('game', {})
        
        if not game:
            return jsonify({
                'success': False,
                'error': '缺少游戏信息'
            }), 400
        
        game_title = game.get('title', '')
        steam_app_id = game.get('app_id', '')
        
        logger.info(f"Fetching price history for game: {game_title} (app_id: {steam_app_id})")
        
        price_history = xiaoheihe_crawler.get_game_price_info(game)
        
        if price_history:
            return jsonify({
                'success': True,
                'price_history': price_history
            })
        else:
            return jsonify({
                'success': False,
                'error': '未找到该游戏的价格历史信息'
            }), 404
            
    except Exception as e:
        logger.error(f"Error fetching price history: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/games/<app_id>/price-history', methods=['GET'])
def get_steam_game_price_history(app_id):
    try:
        logger.info(f"Fetching price history for Steam app_id: {app_id}")
        
        game = {
            'title': '',
            'app_id': app_id
        }
        
        price_history = xiaoheihe_crawler.get_game_price_info(game)
        
        if price_history:
            return jsonify({
                'success': True,
                'price_history': price_history
            })
        else:
            return jsonify({
                'success': False,
                'error': '未找到该游戏的价格历史信息'
            }), 404
            
    except Exception as e:
        logger.error(f"Error fetching price history for app_id {app_id}: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(
        debug=settings.DEBUG,
        host=settings.HOST,
        port=settings.PORT
    )
