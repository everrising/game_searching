from typing import List, Dict, Any, Set, Tuple
import networkx as nx
import logging
from datetime import datetime
import hashlib

logger = logging.getLogger(__name__)

GENRE_COLORS = {
    '动作': '#FF6B6B',
    '冒险': '#4ECDC4',
    '角色扮演': '#45B7D1',
    '射击': '#96CEB4',
    '策略': '#FFEAA7',
    '模拟': '#DDA0DD',
    '体育': '#98D8C8',
    '竞速': '#F7DC6F',
    '解谜': '#BB8FCE',
    '休闲': '#F8B500',
    '恐怖': '#8B0000',
    '生存': '#CD5C5C',
    '开放世界': '#2ECC71',
    '独立游戏': '#9B59B6',
    '多人': '#3498DB',
    '单人': '#E74C3C',
    'RPG': '#9B59B6',
    'FPS': '#E74C3C',
    'TPS': '#C0392B',
    'MOBA': '#1ABC9C',
    '卡牌': '#F39C12',
    '塔防': '#27AE60',
    '格斗': '#E67E22',
    '奇幻': '#8E44AD',
    '回合制': '#2980B9',
    '沙盒': '#16A085',
    '像素': '#D35400',
    '复古': '#7F8C8D',
    '合作': '#27AE60',
    '竞技': '#C0392B',
}

DEFAULT_GENRE_COLOR = '#667eea'

GAME_NODE_SIZE_BASE = 20
GENRE_NODE_SIZE_BASE = 40

class GameGraphBuilder:
    def __init__(self):
        self._graph = nx.Graph()
        self._games: Dict[str, Dict[str, Any]] = {}
        self._genres: Set[str] = set()
        self._last_updated: datetime = None
        
    def _get_node_id(self, name: str, node_type: str) -> str:
        hash_input = f"{node_type}_{name}"
        return hashlib.md5(hash_input.encode('utf-8')).hexdigest()[:12]
    
    def _get_genre_color(self, genre: str) -> str:
        for key in GENRE_COLORS:
            if genre.lower() == key.lower() or genre.lower() in key.lower() or key.lower() in genre.lower():
                return GENRE_COLORS[key]
        return DEFAULT_GENRE_COLOR
    
    def add_game(self, game: Dict[str, Any]) -> bool:
        if not game or not game.get('title'):
            return False
        
        game_title = game.get('title', '')
        game_id = self._get_node_id(game_title, 'game')
        
        if game_id in self._games:
            logger.debug(f"Game '{game_title}' already exists in graph, updating...")
        
        game_genres = game.get('genres', [])
        if not isinstance(game_genres, list):
            game_genres = []
        
        self._games[game_id] = {
            'id': game_id,
            'title': game_title,
            'app_id': game.get('app_id', ''),
            'url': game.get('url', ''),
            'image_url': game.get('image_url', game.get('capsule_image', '')),
            'capsule_image': game.get('capsule_image', ''),
            'genres': game_genres,
            'description': game.get('description', ''),
            'release_date': game.get('release_date', ''),
            'price': game.get('price', ''),
            'review': game.get('review', ''),
            'score': game.get('score', ''),
            'source': game.get('source', 'Unknown'),
            'match_score': game.get('match_score', 0),
            'added_at': datetime.now().isoformat()
        }
        
        self._graph.add_node(
            game_id,
            label=game_title,
            type='game',
            title=game_title,
            image_url=game.get('image_url', ''),
            capsule_image=game.get('capsule_image', ''),
            source=game.get('source', 'Unknown'),
            size=GAME_NODE_SIZE_BASE
        )
        
        for genre in game_genres:
            if not genre:
                continue
            
            genre_id = self._get_node_id(genre, 'genre')
            self._genres.add(genre)
            
            if not self._graph.has_node(genre_id):
                self._graph.add_node(
                    genre_id,
                    label=genre,
                    type='genre',
                    color=self._get_genre_color(genre),
                    size=GENRE_NODE_SIZE_BASE
                )
            
            if not self._graph.has_edge(game_id, genre_id):
                self._graph.add_edge(
                    game_id,
                    genre_id,
                    relationship='belongs_to',
                    weight=1.0
                )
        
        self._last_updated = datetime.now()
        logger.debug(f"Added/updated game: {game_title} with genres: {game_genres}")
        return True
    
    def add_games(self, games: List[Dict[str, Any]]) -> int:
        added_count = 0
        for game in games:
            if self.add_game(game):
                added_count += 1
        
        self._update_genre_sizes()
        logger.info(f"Added {added_count} games to graph. Total: {len(self._games)} games, {len(self._genres)} genres")
        return added_count
    
    def _update_genre_sizes(self):
        for genre in self._genres:
            genre_id = self._get_node_id(genre, 'genre')
            if self._graph.has_node(genre_id):
                neighbors = list(self._graph.neighbors(genre_id))
                game_count = len([n for n in neighbors if self._graph.nodes[n].get('type') == 'game'])
                self._graph.nodes[genre_id]['size'] = GENRE_NODE_SIZE_BASE + min(game_count * 3, 30)
                self._graph.nodes[genre_id]['game_count'] = game_count
    
    def get_graph_data(self) -> Dict[str, Any]:
        nodes = []
        edges = []
        
        genre_game_count = {}
        for node_id in self._graph.nodes():
            node_data = self._graph.nodes[node_id]
            if node_data.get('type') == 'genre':
                neighbors = list(self._graph.neighbors(node_id))
                game_count = len([n for n in neighbors if self._graph.nodes[n].get('type') == 'game'])
                genre_game_count[node_data.get('label', '')] = game_count
        
        for node_id in self._graph.nodes():
            node_data = self._graph.nodes[node_id].copy()
            node_data['id'] = node_id
            
            if node_data.get('type') == 'game':
                game_info = self._games.get(node_id, {})
                node_data['description'] = game_info.get('description', '')
                node_data['release_date'] = game_info.get('release_date', '')
                node_data['price'] = game_info.get('price', '')
                node_data['review'] = game_info.get('review', '')
                node_data['score'] = game_info.get('score', '')
                node_data['app_id'] = game_info.get('app_id', '')
                node_data['url'] = game_info.get('url', '')
                node_data['match_score'] = game_info.get('match_score', 0)
                
                game_genres = game_info.get('genres', [])
                if game_genres:
                    primary_genre = game_genres[0] if game_genres else ''
                    node_data['color'] = self._get_genre_color(primary_genre)
                else:
                    node_data['color'] = '#667eea'
            
            nodes.append(node_data)
        
        for source, target in self._graph.edges():
            edge_data = self._graph.edges[source, target].copy()
            edge_data['source'] = source
            edge_data['target'] = target
            edges.append(edge_data)
        
        return {
            'nodes': nodes,
            'edges': edges,
            'stats': {
                'total_nodes': len(nodes),
                'total_edges': len(edges),
                'game_count': len(self._games),
                'genre_count': len(self._genres),
                'last_updated': self._last_updated.isoformat() if self._last_updated else None,
                'genre_game_counts': genre_game_count
            }
        }
    
    def get_games_by_genre(self, genre: str) -> List[Dict[str, Any]]:
        genre_id = self._get_node_id(genre, 'genre')
        if not self._graph.has_node(genre_id):
            return []
        
        game_ids = []
        for neighbor in self._graph.neighbors(genre_id):
            if self._graph.nodes[neighbor].get('type') == 'game':
                game_ids.append(neighbor)
        
        return [self._games[gid] for gid in game_ids if gid in self._games]
    
    def get_genres_by_game(self, game_title: str) -> List[str]:
        game_id = self._get_node_id(game_title, 'game')
        if not self._graph.has_node(game_id):
            return []
        
        genres = []
        for neighbor in self._graph.neighbors(game_id):
            if self._graph.nodes[neighbor].get('type') == 'genre':
                genres.append(self._graph.nodes[neighbor].get('label', ''))
        
        return genres
    
    def clear(self):
        self._graph.clear()
        self._games.clear()
        self._genres.clear()
        self._last_updated = None
        logger.info("Game graph cleared")
    
    def get_all_games(self) -> List[Dict[str, Any]]:
        return list(self._games.values())
    
    def get_all_genres(self) -> List[str]:
        return list(self._genres)
    
    def get_genre_distribution(self) -> Dict[str, int]:
        distribution = {}
        for genre in self._genres:
            games = self.get_games_by_genre(genre)
            distribution[genre] = len(games)
        return dict(sorted(distribution.items(), key=lambda x: x[1], reverse=True))


game_graph = GameGraphBuilder()
