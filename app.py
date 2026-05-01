from flask import Flask, render_template, request, jsonify
from crawlers.steam_crawler import SteamCrawler
from crawlers.ign_crawler import IgnCrawler
from crawlers.game_detail_crawler import GameDetailCrawler
from llm.generator import GameDescriptionGenerator
from graph_builder import game_graph
import settings
from utils.security import setup_secure_logging
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from player_profile import profile_manager, PlayerProfile, GameHistoryEntry
from emotion_system import analyze_game_emotions, get_all_emotions, EMOTION_DEFINITIONS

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
    
    def get(self, key: str) -> Any:
        if key in self._cache:
            cached = self._cache[key]
            if (datetime.now() - cached['timestamp']).total_seconds() < self._ttl:
                return cached['data']
            else:
                del self._cache[key]
        return None
    
    def set(self, key: str, data: Any):
        self._cache[key] = {
            'data': data,
            'timestamp': datetime.now()
        }

game_cache = GameCache(ttl_seconds=300)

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

def build_genre_synonym_map() -> Dict[str, List[str]]:
    """
    构建游戏类型同义词映射表
    用于灵活匹配相关类型，如"动作"匹配"动作冒险"、"动作角色扮演"等
    """
    synonym_map = {}
    
    for category, synonyms in KEYWORD_SYNONYMS.items():
        for syn in synonyms:
            syn_lower = syn.lower()
            if syn_lower not in synonym_map:
                synonym_map[syn_lower] = []
            for s in synonyms:
                if s.lower() != syn_lower:
                    synonym_map[syn_lower].append(s.lower())
    
    return synonym_map

GENRE_SYNONYM_MAP = build_genre_synonym_map()

def calculate_genre_match_score(
    game_genres: List[str],
    explicit_genres: List[str],
    profile_genres: List[str]
) -> float:
    """
    计算游戏类型匹配分数
    
    评分规则：
    1. 明确类型完全匹配：+5分（最高优先级）
    2. 明确类型部分匹配（如"动作"匹配"动作冒险"）：+3分
    3. 明确类型同义词匹配：+2分
    4. 画像类型完全匹配：+2分
    5. 画像类型部分匹配：+1分
    
    多标签游戏：只要有一个标签匹配，就获得相应分数
    """
    score = 0.0
    
    game_genres_lower = [g.lower() for g in game_genres]
    
    for explicit_genre in explicit_genres:
        eg_lower = explicit_genre.lower()
        
        for gg_lower in game_genres_lower:
            if eg_lower == gg_lower:
                score += 5.0
                break
            elif eg_lower in gg_lower or gg_lower in eg_lower:
                score += 3.0
                break
        
        if eg_lower in GENRE_SYNONYM_MAP:
            for synonym in GENRE_SYNONYM_MAP[eg_lower]:
                for gg_lower in game_genres_lower:
                    if synonym in gg_lower or gg_lower in synonym:
                        score += 2.0
                        break
                else:
                    continue
                break
    
    for profile_genre in profile_genres:
        pg_lower = profile_genre.lower()
        
        for gg_lower in game_genres_lower:
            if pg_lower == gg_lower:
                score += 2.0
                break
            elif pg_lower in gg_lower or gg_lower in pg_lower:
                score += 1.0
                break
    
    return score

def game_matches_genres_flexible(
    game: Dict[str, Any],
    explicit_genres: List[str]
) -> Tuple[bool, float]:
    """
    灵活检查游戏是否匹配类型，并返回匹配分数
    
    返回：
    - 是否匹配（bool）
    - 匹配分数（float）
    """
    if not explicit_genres:
        return (True, 0.0)
    
    game_genres = [g.lower() for g in game.get('genres', [])]
    
    if not game_genres:
        inferred = infer_game_genre_from_title(game.get('title', ''))
        if inferred:
            game_genres = [g.lower() for g in inferred]
    
    total_score = 0.0
    matched = False
    
    for explicit_genre in explicit_genres:
        eg_lower = explicit_genre.lower()
        
        for gg_lower in game_genres:
            if eg_lower == gg_lower:
                total_score += 5.0
                matched = True
                break
            elif eg_lower in gg_lower:
                total_score += 3.0
                matched = True
                break
            elif gg_lower in eg_lower:
                total_score += 2.0
                matched = True
                break
        
        if eg_lower in GENRE_SYNONYM_MAP:
            for synonym in GENRE_SYNONYM_MAP[eg_lower]:
                for gg_lower in game_genres:
                    if synonym in gg_lower:
                        total_score += 1.5
                        matched = True
                        break
                else:
                    continue
                break
    
    return (matched, total_score)

def filter_and_rank_games(
    games: List[Dict[str, Any]],
    search_keywords: List[str],
    explicit_genres: List[str],
    profile_genres: List[str] = None
) -> List[Dict[str, Any]]:
    """
    筛选和排序游戏 - 灵活处理多标签游戏
    
    优先级规则：
    1. 首先匹配用户明确选择的类型（灵活匹配，支持部分匹配和同义词）
    2. 类型匹配的游戏都保留，按分数排序
    3. 画像类型仅影响排序权重，不影响筛选条件
    4. 如果没有匹配类型的游戏，返回空列表（不引入无关游戏）
    
    参数:
        games: 游戏列表
        search_keywords: 搜索关键词
        explicit_genres: 用户明确选择的类型（灵活匹配）
        profile_genres: 画像推荐的类型（仅影响排序）
    """
    if not games:
        return []
    
    profile_genres = profile_genres or []
    has_explicit_genres = bool(explicit_genres)
    has_search_keywords = bool(search_keywords)
    
    all_preferred_genres = list(set(explicit_genres + profile_genres))
    expanded_keywords = expand_keywords(search_keywords)
    
    logger.info(f"Filter criteria - keywords: {search_keywords}, explicit genres: {explicit_genres}, profile genres: {profile_genres}")
    
    matched_games = []
    
    for game in games:
        game_genres = [g.lower() for g in game.get('genres', [])]
        if not game_genres:
            inferred = infer_game_genre_from_title(game.get('title', ''))
            if inferred:
                game_genres = [g.lower() for g in inferred]
        
        genre_match_result = game_matches_genres_flexible(game, explicit_genres)
        genre_matched = genre_match_result[0]
        genre_score = genre_match_result[1]
        
        if has_explicit_genres and not genre_matched:
            continue
        
        keyword_score = calculate_match_score(game, search_keywords, all_preferred_genres, expanded_keywords)
        
        extra_genre_score = calculate_genre_match_score(game_genres, [], profile_genres)
        
        total_score = keyword_score + genre_score + extra_genre_score
        
        game_copy = game.copy()
        game_copy['match_score'] = total_score
        game_copy['genre_match_score'] = genre_score
        game_copy['keyword_score'] = keyword_score
        matched_games.append(game_copy)
    
    logger.info(f"After genre filter: {len(matched_games)} games matched out of {len(games)}")
    
    if has_search_keywords:
        scored_with_keyword = [g for g in matched_games if g['keyword_score'] > 0]
        scored_with_keyword.sort(key=lambda x: (x['match_score'], x.get('release_date', '')), reverse=True)
        
        scored_without_keyword = [g for g in matched_games if g['keyword_score'] == 0]
        scored_without_keyword.sort(key=lambda x: (x['genre_match_score'], x.get('release_date', '')), reverse=True)
        
        if scored_with_keyword:
            logger.info(f"Found {len(scored_with_keyword)} games with keyword match, {len(scored_without_keyword)} with genre match only")
            result = scored_with_keyword + scored_without_keyword
        else:
            logger.info(f"No keyword matches, returning {len(scored_without_keyword)} games with genre match only")
            result = scored_without_keyword
    else:
        matched_games.sort(key=lambda x: (x['match_score'], x.get('release_date', '')), reverse=True)
        result = matched_games
    
    if has_explicit_genres and not result:
        logger.info("No games matched the explicit genre criteria")
    
    return result[:settings.MAX_RECOMMENDATIONS * 2]

def calculate_player_profile_score(game: Dict[str, Any], profile: PlayerProfile) -> float:
    score = 0.0
    
    top_genres = profile.get_top_genres(limit=10)
    game_genres = [g.lower() for g in game.get('genres', [])]
    
    for i, pref_genre in enumerate(top_genres):
        genre_weight = 1.0 - (i * 0.1)
        for game_genre in game_genres:
            if pref_genre.lower() in game_genre or game_genre in pref_genre.lower():
                score += 10.0 * genre_weight
                break
    
    for pref_genre in profile.favorite_genres:
        for game_genre in game_genres:
            if pref_genre.lower() in game_genre or game_genre in pref_genre.lower():
                score += 15.0
                break
    
    for disliked_genre in profile.disliked_genres:
        for game_genre in game_genres:
            if disliked_genre.lower() in game_genre or game_genre in disliked_genre.lower():
                score -= 20.0
                break
    
    for history_entry in profile.game_history:
        history_genres = [g.lower() for g in history_entry.genres]
        for hg in history_genres:
            for gg in game_genres:
                if hg in gg or gg in hg:
                    rating_bonus = (history_entry.rating - 3) * 2.0
                    playtime_bonus = min(history_entry.playtime_hours / 10.0, 3.0)
                    score += rating_bonus + playtime_bonus
                    break
    
    return score

def separate_classic_and_recent(games: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    recent_games = []
    classic_games = []
    
    for game in games:
        release_date_str = game.get('release_date', '')
        
        is_classic = False
        if '201' in release_date_str and '202' not in release_date_str:
            try:
                year = int(''.join([c for c in release_date_str if c.isdigit()][:4]))
                if year < 2020:
                    is_classic = True
            except:
                pass
        
        game_title = game.get('title', '').lower()
        classic_keywords = ['经典', '重制版', '复刻', '重置', 'remake', 'remaster', 'hd', '高清', '周年', '周年纪念']
        for keyword in classic_keywords:
            if keyword in game_title:
                is_classic = True
                break
        
        game_copy = game.copy()
        if is_classic:
            game_copy['is_classic'] = True
            classic_games.append(game_copy)
        else:
            game_copy['is_classic'] = False
            recent_games.append(game_copy)
    
    return {
        'recent': recent_games,
        'classic': classic_games
    }

def enhance_game_with_emotions(game: Dict[str, Any]) -> Dict[str, Any]:
    emotions = analyze_game_emotions(game)
    game_copy = game.copy()
    game_copy['emotions'] = emotions
    if emotions:
        game_copy['primary_emotion'] = emotions[0]
    return game_copy

def get_player_preferences(profile_id: Optional[str]) -> Dict[str, Any]:
    if not profile_id:
        return {
            'preferred_genres': [],
            'top_genres': [],
            'disliked_genres': [],
            'weekly_playtime': None,
            'profile_used': False
        }
    
    profile = profile_manager.load_profile(profile_id)
    if not profile:
        return {
            'preferred_genres': [],
            'top_genres': [],
            'disliked_genres': [],
            'weekly_playtime': None,
            'profile_used': False
        }
    
    return {
        'profile_id': profile.profile_id,
        'player_name': profile.player_name,
        'preferred_genres': profile.favorite_genres,
        'top_genres': profile.get_top_genres(limit=10),
        'disliked_genres': profile.disliked_genres,
        'weekly_playtime': profile.weekly_playtime_hours,
        'playtime_category': profile.get_playtime_category(),
        'game_history_count': len(profile.game_history),
        'profile_used': True
    }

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
        explicit_genres = data.get('genres', [])
        profile_id = data.get('profile_id', '').strip()
        
        search_keywords = [k.strip() for k in user_input.split() if k.strip()] if user_input else []
        
        player_profile = None
        profile_prefs = get_player_preferences(profile_id)
        profile_genres = []
        
        if profile_prefs.get('profile_used'):
            player_profile = profile_manager.load_profile(profile_id)
            if player_profile:
                profile_genres = profile_prefs.get('top_genres', [])
                logger.info(f"Using player profile: {profile_id} - top genres (for sorting only): {profile_genres}")
        
        logger.info(f"Recommendation request - keywords: {search_keywords}, explicit genres: {explicit_genres}, profile genres: {profile_genres}, profile_id: {profile_id}")
        
        search_genres_for_fetch = explicit_genres if explicit_genres else profile_genres
        games_data = fetch_games_from_sources(search_keywords, search_genres_for_fetch)
        all_games = games_data.get('games', [])
        source_counts = games_data.get('source_counts', {})
        
        if not all_games:
            return jsonify({
                'success': True,
                'count': 0,
                'recent_recommendations': [],
                'classic_recommendations': [],
                'message': '暂时无法获取游戏数据，请稍后再试',
                'player_profile': profile_prefs
            })
        
        all_games = [enhance_game_with_emotions(g) for g in all_games]
        
        separated = separate_classic_and_recent(all_games)
        recent_games = separated.get('recent', [])
        classic_games = separated.get('classic', [])
        
        if player_profile:
            for game in recent_games:
                profile_score = calculate_player_profile_score(game, player_profile)
                game['profile_score'] = profile_score
                game['match_score'] = game.get('match_score', 0) + profile_score * 0.5
            
            for game in classic_games:
                profile_score = calculate_player_profile_score(game, player_profile)
                game['profile_score'] = profile_score
                game['match_score'] = game.get('match_score', 0) + profile_score * 0.5
        
        recommended_recent = filter_and_rank_games(recent_games, search_keywords, explicit_genres, profile_genres)
        recommended_classic = filter_and_rank_games(classic_games, search_keywords, explicit_genres, profile_genres)
        
        max_recs = settings.MAX_RECOMMENDATIONS
        
        logger.info(f"Filtered - recent: {len(recommended_recent)}, classic: {len(recommended_classic)} (explicit genres: {explicit_genres})")
        
        recent_descriptions = []
        for game in recommended_recent[:max_recs]:
            try:
                description = llm_generator.generate_description(game, user_input)
                recent_descriptions.append({
                    'game': game,
                    'description': description
                })
            except Exception as e:
                logger.error(f"Error generating description for {game.get('title')}: {e}")
                recent_descriptions.append({
                    'game': game,
                    'description': f"**{game.get('title')}**\n\n{game.get('description', '暂无详细描述')}"
                })
        
        classic_descriptions = []
        for game in recommended_classic[:max_recs]:
            try:
                description = llm_generator.generate_description(game, user_input)
                classic_descriptions.append({
                    'game': game,
                    'description': description
                })
            except Exception as e:
                logger.error(f"Error generating description for {game.get('title')}: {e}")
                classic_descriptions.append({
                    'game': game,
                    'description': f"**{game.get('title')}**\n\n{game.get('description', '暂无详细描述')}"
                })
        
        total_count = len(recent_descriptions) + len(classic_descriptions)
        
        if not recent_descriptions and not classic_descriptions and explicit_genres:
            return jsonify({
                'success': True,
                'count': 0,
                'recent_recommendations': [],
                'classic_recommendations': [],
                'message': f'未找到符合您选择的类型（{", ".join(explicit_genres)}）的游戏，该位置已空出',
                'player_profile': profile_prefs,
                'search_criteria': {
                    'keywords': search_keywords,
                    'expanded_keywords': expand_keywords(search_keywords),
                    'explicit_genres': explicit_genres,
                    'profile_genres': profile_genres
                },
                'total_games_analyzed': len(all_games),
                'recent_games_count': len(recent_games),
                'classic_games_count': len(classic_games),
                'source_stats': {
                    'steam': source_counts.get('steam', 0),
                    'ign': source_counts.get('ign', 0)
                },
                'emotion_definitions': get_all_emotions()
            })
        
        return jsonify({
            'success': True,
            'count': total_count,
            'recent_recommendations': recent_descriptions,
            'classic_recommendations': classic_descriptions,
            'search_criteria': {
                'keywords': search_keywords,
                'expanded_keywords': expand_keywords(search_keywords),
                'explicit_genres': explicit_genres,
                'profile_genres': profile_genres
            },
            'total_games_analyzed': len(all_games),
            'recent_games_count': len(recent_games),
            'classic_games_count': len(classic_games),
            'source_stats': {
                'steam': source_counts.get('steam', 0),
                'ign': source_counts.get('ign', 0)
            },
            'player_profile': profile_prefs,
            'emotion_definitions': get_all_emotions()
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

@app.route('/api/profile', methods=['POST'])
def create_profile():
    try:
        data = request.get_json() or {}
        player_name = data.get('player_name', '').strip()
        weekly_playtime = float(data.get('weekly_playtime', 10.0))
        preferred_platforms = data.get('preferred_platforms', ['PC'])
        favorite_genres = data.get('favorite_genres', [])
        disliked_genres = data.get('disliked_genres', [])
        
        profile = profile_manager.create_profile(player_name)
        profile.weekly_playtime_hours = weekly_playtime
        profile.preferred_platforms = preferred_platforms
        profile.favorite_genres = favorite_genres
        profile.disliked_genres = disliked_genres
        
        profile_manager.save_profile(profile)
        
        return jsonify({
            'success': True,
            'profile_id': profile.profile_id,
            'player_name': profile.player_name,
            'message': '玩家画像创建成功'
        })
    except Exception as e:
        logger.error(f"Error creating profile: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/profile/<profile_id>', methods=['GET'])
def get_profile(profile_id):
    try:
        profile = profile_manager.load_profile(profile_id)
        if not profile:
            return jsonify({
                'success': False,
                'error': '玩家画像不存在'
            }), 404
        
        return jsonify({
            'success': True,
            'profile': profile.to_dict()
        })
    except Exception as e:
        logger.error(f"Error getting profile: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/profile/<profile_id>', methods=['PUT'])
def update_profile(profile_id):
    try:
        profile = profile_manager.load_profile(profile_id)
        if not profile:
            return jsonify({
                'success': False,
                'error': '玩家画像不存在'
            }), 404
        
        data = request.get_json() or {}
        
        if 'player_name' in data:
            profile.player_name = data.get('player_name', '').strip()
        
        if 'weekly_playtime' in data:
            profile.weekly_playtime_hours = float(data.get('weekly_playtime', 10.0))
        
        if 'preferred_platforms' in data:
            profile.preferred_platforms = data.get('preferred_platforms', ['PC'])
        
        if 'favorite_genres' in data:
            profile.favorite_genres = data.get('favorite_genres', [])
        
        if 'disliked_genres' in data:
            profile.disliked_genres = data.get('disliked_genres', [])
        
        profile_manager.save_profile(profile)
        
        return jsonify({
            'success': True,
            'profile': profile.to_dict(),
            'message': '玩家画像更新成功'
        })
    except Exception as e:
        logger.error(f"Error updating profile: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/profile/<profile_id>', methods=['DELETE'])
def delete_profile(profile_id):
    try:
        success = profile_manager.delete_profile(profile_id)
        if not success:
            return jsonify({
                'success': False,
                'error': '玩家画像不存在或删除失败'
            }), 404
        
        return jsonify({
            'success': True,
            'message': '玩家画像删除成功'
        })
    except Exception as e:
        logger.error(f"Error deleting profile: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/profiles', methods=['GET'])
def list_profiles():
    try:
        profiles = profile_manager.list_profiles()
        return jsonify({
            'success': True,
            'count': len(profiles),
            'profiles': profiles
        })
    except Exception as e:
        logger.error(f"Error listing profiles: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/profile/<profile_id>/history', methods=['POST'])
def add_game_history(profile_id):
    try:
        profile = profile_manager.load_profile(profile_id)
        if not profile:
            return jsonify({
                'success': False,
                'error': '玩家画像不存在'
            }), 404
        
        data = request.get_json() or {}
        
        game_title = data.get('game_title', '').strip()
        if not game_title:
            return jsonify({
                'success': False,
                'error': '游戏名称不能为空'
            }), 400
        
        genres = data.get('genres', [])
        playtime_hours = float(data.get('playtime_hours', 0.0))
        rating = int(data.get('rating', 5))
        platform = data.get('platform', 'PC')
        last_played = data.get('last_played', None)
        
        entry = GameHistoryEntry(
            game_title=game_title,
            genres=genres,
            playtime_hours=playtime_hours,
            rating=rating,
            platform=platform,
            last_played=last_played
        )
        
        profile.add_game_history(entry)
        profile_manager.save_profile(profile)
        
        return jsonify({
            'success': True,
            'message': '游戏历史添加成功',
            'game_history': [g.to_dict() for g in profile.game_history]
        })
    except Exception as e:
        logger.error(f"Error adding game history: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/profile/<profile_id>/history', methods=['GET'])
def get_game_history(profile_id):
    try:
        profile = profile_manager.load_profile(profile_id)
        if not profile:
            return jsonify({
                'success': False,
                'error': '玩家画像不存在'
            }), 404
        
        return jsonify({
            'success': True,
            'game_history': [g.to_dict() for g in profile.game_history],
            'top_genres': profile.get_top_genres(limit=10),
            'playtime_category': profile.get_playtime_category()
        })
    except Exception as e:
        logger.error(f"Error getting game history: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/emotions', methods=['GET'])
def get_emotions():
    try:
        return jsonify({
            'success': True,
            'emotions': get_all_emotions()
        })
    except Exception as e:
        logger.error(f"Error getting emotions: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/games/emotions', methods=['POST'])
def analyze_game_emotions_endpoint():
    try:
        data = request.get_json() or {}
        game = data.get('game', {})
        
        if not game:
            return jsonify({
                'success': False,
                'error': '缺少游戏信息'
            }), 400
        
        emotions = analyze_game_emotions(game)
        
        return jsonify({
            'success': True,
            'emotions': emotions,
            'primary_emotion': emotions[0] if emotions else None
        })
    except Exception as e:
        logger.error(f"Error analyzing game emotions: {str(e)}", exc_info=True)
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
