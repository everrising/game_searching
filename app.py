from flask import Flask, render_template, request, jsonify
from crawlers.steam_crawler import SteamCrawler
from crawlers.ign_crawler import IgnCrawler
from llm.generator import GameDescriptionGenerator
from utils.config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)

steam_crawler = SteamCrawler()
ign_crawler = IgnCrawler()
llm_generator = GameDescriptionGenerator()

GAME_GENRES = [
    "动作", "冒险", "角色扮演", "射击", "策略", "模拟",
    "体育", "竞速", "解谜", "休闲", "恐怖", "生存",
    "开放世界", "独立游戏", "多人", "单人"
]

@app.route('/')
def index():
    return render_template('index.html', genres=GAME_GENRES)

@app.route('/api/games/recent', methods=['GET'])
def get_recent_games():
    try:
        source = request.args.get('source', 'all')
        games = []
        
        if source in ['all', 'steam']:
            steam_games = steam_crawler.get_recent_games()
            games.extend(steam_games)
        
        if source in ['all', 'ign']:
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
        data = request.get_json()
        user_input = data.get('input', '')
        preferred_genres = data.get('genres', [])
        
        if not user_input and not preferred_genres:
            return jsonify({
                'success': False,
                'error': '请提供搜索关键词或选择游戏类型'
            }), 400
        
        recent_games = []
        try:
            steam_games = steam_crawler.get_recent_games()
            recent_games.extend(steam_games)
        except Exception as e:
            logger.warning(f"Steam crawler error: {e}")
        
        try:
            ign_games = ign_crawler.get_recent_games()
            recent_games.extend(ign_games)
        except Exception as e:
            logger.warning(f"IGN crawler error: {e}")
        
        if not recent_games:
            return jsonify({
                'success': True,
                'count': 0,
                'games': [],
                'message': '暂时无法获取游戏数据，请稍后再试'
            })
        
        recommended_games = filter_games(recent_games, user_input, preferred_genres)
        
        generated_descriptions = []
        for game in recommended_games[:5]:
            try:
                description = llm_generator.generate_description(game, user_input)
                generated_descriptions.append({
                    'game': game,
                    'description': description
                })
            except Exception as e:
                logger.error(f"Error generating description for {game.get('title')}: {e}")
                generated_descriptions.append({
                    'game': game,
                    'description': f"**{game.get('title')}**\n\n{game.get('description', '暂无详细描述')}"
                })
        
        return jsonify({
            'success': True,
            'count': len(generated_descriptions),
            'recommendations': generated_descriptions
        })
    except Exception as e:
        logger.error(f"Error in recommendation: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def filter_games(games, user_input, preferred_genres):
    filtered = []
    search_keywords = user_input.lower().split() if user_input else []
    
    for game in games:
        score = 0
        game_title = game.get('title', '').lower()
        game_description = game.get('description', '').lower()
        game_genres = [g.lower() for g in game.get('genres', [])]
        
        if search_keywords:
            for keyword in search_keywords:
                if keyword in game_title:
                    score += 5
                if keyword in game_description:
                    score += 2
                for genre in game_genres:
                    if keyword in genre:
                        score += 4
                    if genre in keyword:
                        score += 3
        
        if preferred_genres:
            for pref_genre in preferred_genres:
                pref_genre_lower = pref_genre.lower()
                for game_genre in game_genres:
                    if pref_genre_lower in game_genre or game_genre in pref_genre_lower:
                        score += 3
        
        game['match_score'] = score
        filtered.append(game)
    
    if search_keywords or preferred_genres:
        scored_games = [g for g in filtered if g['match_score'] > 0]
        if scored_games:
            filtered = scored_games
        else:
            logger.info("No exact matches found, returning recent games as fallback")
    
    filtered.sort(key=lambda x: (x.get('match_score', 0), x.get('release_date', '')), reverse=True)
    return filtered[:10]

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
