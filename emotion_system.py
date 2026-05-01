from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

EMOTION_DEFINITIONS = {
    "excitement": {
        "emoji": "🤩",
        "name": "兴奋",
        "description": "充满期待和热情",
        "color": "#FF6B6B"
    },
    "joy": {
        "emoji": "😊",
        "name": "愉悦",
        "description": "轻松愉快的心情",
        "color": "#4ECDC4"
    },
    "challenge": {
        "emoji": "💪",
        "name": "挑战",
        "description": "需要努力和技巧",
        "color": "#45B7D1"
    },
    "fear": {
        "emoji": "😨",
        "name": "紧张",
        "description": "惊险刺激的体验",
        "color": "#8B0000"
    },
    "peaceful": {
        "emoji": "🧘",
        "name": "平静",
        "description": "放松舒缓的感觉",
        "color": "#98D8C8"
    },
    "mystery": {
        "emoji": "🤔",
        "name": "好奇",
        "description": "充满未知和探索",
        "color": "#9B59B6"
    },
    "competitive": {
        "emoji": "⚔️",
        "name": "竞技",
        "description": "对抗和竞争",
        "color": "#E74C3C"
    },
    "cooperative": {
        "emoji": "🤝",
        "name": "协作",
        "description": "团队合作精神",
        "color": "#27AE60"
    },
    "creative": {
        "emoji": "🎨",
        "name": "创造",
        "description": "发挥想象力",
        "color": "#F39C12"
    },
    "nostalgia": {
        "emoji": "🥰",
        "name": "怀旧",
        "description": "经典回味",
        "color": "#E67E22"
    }
}

GENRE_EMOTION_MAP = {
    "动作": {"primary": ["excitement", "challenge"], "weights": {"excitement": 0.85, "challenge": 0.8, "competitive": 0.5}},
    "冒险": {"primary": ["excitement", "mystery"], "weights": {"excitement": 0.7, "mystery": 0.75, "joy": 0.4}},
    "角色扮演": {"primary": ["excitement", "mystery"], "weights": {"excitement": 0.85, "mystery": 0.8, "creative": 0.6, "challenge": 0.6}},
    "射击": {"primary": ["excitement", "challenge"], "weights": {"excitement": 0.9, "challenge": 0.85, "competitive": 0.7, "fear": 0.3}},
    "策略": {"primary": ["challenge", "creative"], "weights": {"challenge": 0.9, "creative": 0.7, "competitive": 0.5}},
    "模拟": {"primary": ["peaceful", "creative"], "weights": {"peaceful": 0.85, "creative": 0.8, "joy": 0.5}},
    "体育": {"primary": ["excitement", "competitive"], "weights": {"excitement": 0.8, "competitive": 0.9, "challenge": 0.7}},
    "竞速": {"primary": ["excitement", "challenge"], "weights": {"excitement": 0.9, "challenge": 0.8, "competitive": 0.7}},
    "解谜": {"primary": ["mystery", "challenge"], "weights": {"mystery": 0.8, "challenge": 0.8, "joy": 0.4}},
    "休闲": {"primary": ["peaceful", "joy"], "weights": {"peaceful": 0.95, "joy": 0.85, "creative": 0.4}},
    "恐怖": {"primary": ["fear", "mystery"], "weights": {"fear": 0.95, "mystery": 0.8, "challenge": 0.5}},
    "生存": {"primary": ["challenge", "fear"], "weights": {"challenge": 0.85, "fear": 0.7, "excitement": 0.5, "mystery": 0.4}},
    "开放世界": {"primary": ["excitement", "mystery"], "weights": {"excitement": 0.9, "mystery": 0.85, "creative": 0.6, "joy": 0.5}},
    "独立游戏": {"primary": ["creative", "mystery"], "weights": {"creative": 0.9, "mystery": 0.7, "joy": 0.5, "nostalgia": 0.4}},
    "多人": {"primary": ["competitive", "cooperative"], "weights": {"competitive": 0.85, "cooperative": 0.75, "excitement": 0.6, "joy": 0.5}},
    "单人": {"primary": ["mystery", "peaceful"], "weights": {"mystery": 0.8, "peaceful": 0.7, "joy": 0.5}},
    "RPG": {"primary": ["excitement", "mystery"], "weights": {"excitement": 0.85, "mystery": 0.8, "creative": 0.6, "challenge": 0.6}},
    "FPS": {"primary": ["excitement", "challenge"], "weights": {"excitement": 0.9, "challenge": 0.85, "competitive": 0.8}},
    "TPS": {"primary": ["excitement", "challenge"], "weights": {"excitement": 0.8, "challenge": 0.75, "competitive": 0.7}},
    "MOBA": {"primary": ["competitive", "excitement"], "weights": {"competitive": 0.9, "excitement": 0.85, "challenge": 0.7, "cooperative": 0.6}},
    "卡牌": {"primary": ["challenge", "strategy"], "weights": {"challenge": 0.8, "strategy": 0.7, "competitive": 0.5}},
    "塔防": {"primary": ["challenge", "strategy"], "weights": {"challenge": 0.85, "strategy": 0.8, "creative": 0.5}},
    "格斗": {"primary": ["competitive", "excitement"], "weights": {"competitive": 0.9, "excitement": 0.8, "challenge": 0.7}},
    "奇幻": {"primary": ["mystery", "excitement"], "weights": {"mystery": 0.8, "excitement": 0.75, "creative": 0.5}},
    "科幻": {"primary": ["mystery", "excitement"], "weights": {"mystery": 0.8, "excitement": 0.75, "creative": 0.6}},
    "历史": {"primary": ["nostalgia", "mystery"], "weights": {"nostalgia": 0.7, "mystery": 0.6, "challenge": 0.4}},
    "音乐": {"primary": ["joy", "excitement"], "weights": {"joy": 0.9, "excitement": 0.7, "challenge": 0.5}},
    "像素": {"primary": ["nostalgia", "creative"], "weights": {"nostalgia": 0.8, "creative": 0.6, "joy": 0.4}},
    "回合制": {"primary": ["strategy", "peaceful"], "weights": {"strategy": 0.85, "peaceful": 0.7, "challenge": 0.6, "creative": 0.4}},
    "沙盒": {"primary": ["creative", "peaceful"], "weights": {"creative": 0.95, "peaceful": 0.7, "joy": 0.6}},
    "合作": {"primary": ["cooperative", "joy"], "weights": {"cooperative": 0.9, "joy": 0.75, "challenge": 0.4}},
    "竞技": {"primary": ["competitive", "excitement"], "weights": {"competitive": 0.95, "excitement": 0.8, "challenge": 0.75}},
    "怀旧": {"primary": ["nostalgia", "joy"], "weights": {"nostalgia": 0.9, "joy": 0.7}},
    "赛博朋克": {"primary": ["mystery", "excitement"], "weights": {"mystery": 0.9, "excitement": 0.8, "creative": 0.7, "challenge": 0.5}},
    "魂系": {"primary": ["challenge", "excitement"], "weights": {"challenge": 0.95, "excitement": 0.8, "mystery": 0.5, "nostalgia": 0.4}},
    "生存恐怖": {"primary": ["fear", "challenge"], "weights": {"fear": 0.9, "challenge": 0.85, "mystery": 0.6, "excitement": 0.4}},
    "农场模拟": {"primary": ["peaceful", "joy"], "weights": {"peaceful": 0.9, "joy": 0.85, "creative": 0.5, "nostalgia": 0.4}},
    "大逃杀": {"primary": ["excitement", "competitive"], "weights": {"excitement": 0.95, "competitive": 0.9, "challenge": 0.8, "fear": 0.3}},
    "放置": {"primary": ["peaceful", "joy"], "weights": {"peaceful": 0.9, "joy": 0.7, "strategy": 0.4}},
    "经典": {"primary": ["nostalgia", "joy"], "weights": {"nostalgia": 0.95, "joy": 0.7, "challenge": 0.4}},
    "独立": {"primary": ["creative", "mystery"], "weights": {"creative": 0.9, "mystery": 0.7, "joy": 0.5}},
    "2D": {"primary": ["nostalgia", "creative"], "weights": {"nostalgia": 0.7, "creative": 0.6, "joy": 0.4}},
    "3D": {"primary": ["excitement", "mystery"], "weights": {"excitement": 0.7, "mystery": 0.6, "challenge": 0.4}},
    "免费": {"primary": ["joy", "peaceful"], "weights": {"joy": 0.6, "peaceful": 0.5, "competitive": 0.3}},
    "付费": {"primary": ["excitement", "challenge"], "weights": {"excitement": 0.7, "challenge": 0.6, "creative": 0.4}},
    "横版": {"primary": ["nostalgia", "challenge"], "weights": {"nostalgia": 0.7, "challenge": 0.6, "joy": 0.4}},
    "俯视角": {"primary": ["strategy", "challenge"], "weights": {"strategy": 0.7, "challenge": 0.6, "creative": 0.4}},
    "第一人称": {"primary": ["excitement", "immersion"], "weights": {"excitement": 0.8, "immersion": 0.7, "challenge": 0.6, "fear": 0.3}},
    "第三人称": {"primary": ["excitement", "adventure"], "weights": {"excitement": 0.7, "adventure": 0.6, "challenge": 0.5}},
    "roguelike": {"primary": ["challenge", "excitement"], "weights": {"challenge": 0.9, "excitement": 0.8, "mystery": 0.5}},
    "银河城": {"primary": ["mystery", "excitement"], "weights": {"mystery": 0.8, "excitement": 0.7, "challenge": 0.7, "nostalgia": 0.4}},
    "心理恐怖": {"primary": ["fear", "mystery"], "weights": {"fear": 0.9, "mystery": 0.8, "challenge": 0.4}},
    "日式RPG": {"primary": ["mystery", "excitement"], "weights": {"mystery": 0.8, "excitement": 0.7, "challenge": 0.5, "nostalgia": 0.5}},
    "美式RPG": {"primary": ["creative", "mystery"], "weights": {"creative": 0.8, "mystery": 0.7, "excitement": 0.5, "challenge": 0.5}},
    "开放世界RPG": {"primary": ["excitement", "mystery"], "weights": {"excitement": 0.9, "mystery": 0.8, "creative": 0.7, "challenge": 0.6}},
    "模拟经营": {"primary": ["peaceful", "creative"], "weights": {"peaceful": 0.85, "creative": 0.8, "challenge": 0.4, "joy": 0.5}},
    "城市建造": {"primary": ["creative", "peaceful"], "weights": {"creative": 0.9, "peaceful": 0.7, "challenge": 0.5}},
    "战术射击": {"primary": ["challenge", "competitive"], "weights": {"challenge": 0.9, "competitive": 0.85, "excitement": 0.6}},
    "团队射击": {"primary": ["cooperative", "competitive"], "weights": {"cooperative": 0.85, "competitive": 0.8, "excitement": 0.7, "challenge": 0.6}},
    "动作冒险": {"primary": ["excitement", "mystery"], "weights": {"excitement": 0.85, "mystery": 0.75, "challenge": 0.6, "joy": 0.4}},
    "潜行": {"primary": ["mystery", "challenge"], "weights": {"mystery": 0.8, "challenge": 0.85, "excitement": 0.5, "fear": 0.4}},
    "互动电影": {"primary": ["mystery", "emotional"], "weights": {"mystery": 0.85, "emotional": 0.7, "excitement": 0.4}},
    "视觉小说": {"primary": ["mystery", "emotional"], "weights": {"mystery": 0.8, "emotional": 0.7, "peaceful": 0.5}},
    "恋爱模拟": {"primary": ["joy", "emotional"], "weights": {"joy": 0.85, "emotional": 0.8, "peaceful": 0.5}},
    "二次元": {"primary": ["joy", "nostalgia"], "weights": {"joy": 0.8, "nostalgia": 0.6, "emotional": 0.5, "excitement": 0.4}},
    "卡牌构筑": {"primary": ["strategy", "creative"], "weights": {"strategy": 0.85, "creative": 0.7, "challenge": 0.6, "competitive": 0.4}},
    "战棋": {"primary": ["strategy", "challenge"], "weights": {"strategy": 0.9, "challenge": 0.8, "excitement": 0.5, "creative": 0.4}},
    "4X": {"primary": ["strategy", "challenge"], "weights": {"strategy": 0.95, "challenge": 0.8, "creative": 0.6, "excitement": 0.4}},
    "即时战略": {"primary": ["strategy", "challenge"], "weights": {"strategy": 0.9, "challenge": 0.85, "competitive": 0.6, "excitement": 0.5}},
    "丧尸": {"primary": ["fear", "challenge"], "weights": {"fear": 0.8, "challenge": 0.85, "excitement": 0.5, "survival": 0.6}},
    "超能力": {"primary": ["excitement", "creative"], "weights": {"excitement": 0.85, "creative": 0.7, "challenge": 0.5}},
    "太空": {"primary": ["mystery", "excitement"], "weights": {"mystery": 0.85, "excitement": 0.75, "creative": 0.5, "peaceful": 0.4}},
    "时间循环": {"primary": ["mystery", "challenge"], "weights": {"mystery": 0.9, "challenge": 0.7, "creative": 0.5}},
    "艺术": {"primary": ["creative", "peaceful"], "weights": {"creative": 0.9, "peaceful": 0.7, "joy": 0.5, "emotional": 0.4}},
    "手绘": {"primary": ["creative", "peaceful"], "weights": {"creative": 0.8, "peaceful": 0.6, "nostalgia": 0.5, "joy": 0.4}},
    "复古": {"primary": ["nostalgia", "creative"], "weights": {"nostalgia": 0.9, "creative": 0.6, "joy": 0.4, "challenge": 0.4}},
    "8位": {"primary": ["nostalgia", "creative"], "weights": {"nostalgia": 0.9, "creative": 0.6, "joy": 0.4, "challenge": 0.4}},
    "16位": {"primary": ["nostalgia", "creative"], "weights": {"nostalgia": 0.9, "creative": 0.6, "joy": 0.4, "challenge": 0.4}},
    "程序生成": {"primary": ["mystery", "creative"], "weights": {"mystery": 0.8, "creative": 0.7, "challenge": 0.5, "excitement": 0.4}},
    "Roguelite": {"primary": ["challenge", "excitement"], "weights": {"challenge": 0.85, "excitement": 0.8, "mystery": 0.5, "creative": 0.4}},
    "类魂": {"primary": ["challenge", "excitement"], "weights": {"challenge": 0.95, "excitement": 0.8, "mystery": 0.5, "nostalgia": 0.4}},
    "类银河恶魔城": {"primary": ["mystery", "challenge"], "weights": {"mystery": 0.85, "challenge": 0.8, "excitement": 0.6, "nostalgia": 0.5}},
    "平台跳跃": {"primary": ["challenge", "excitement"], "weights": {"challenge": 0.85, "excitement": 0.7, "joy": 0.5, "nostalgia": 0.4}},
    "横版过关": {"primary": ["challenge", "excitement"], "weights": {"challenge": 0.85, "excitement": 0.7, "nostalgia": 0.5, "joy": 0.4}},
    "跑酷": {"primary": ["excitement", "challenge"], "weights": {"excitement": 0.9, "challenge": 0.8, "joy": 0.4}},
    "音乐节奏": {"primary": ["joy", "excitement"], "weights": {"joy": 0.9, "excitement": 0.8, "challenge": 0.6}},
    "音游": {"primary": ["joy", "excitement"], "weights": {"joy": 0.9, "excitement": 0.8, "challenge": 0.6}},
    "消除": {"primary": ["peaceful", "joy"], "weights": {"peaceful": 0.8, "joy": 0.7, "challenge": 0.4}},
    "三消": {"primary": ["peaceful", "joy"], "weights": {"peaceful": 0.8, "joy": 0.7, "challenge": 0.4}},
    "益智": {"primary": ["mystery", "challenge"], "weights": {"mystery": 0.8, "challenge": 0.8, "joy": 0.4, "creative": 0.4}},
    "推理": {"primary": ["mystery", "challenge"], "weights": {"mystery": 0.9, "challenge": 0.7, "excitement": 0.4}},
    "悬疑": {"primary": ["mystery", "fear"], "weights": {"mystery": 0.9, "fear": 0.5, "excitement": 0.5, "challenge": 0.4}},
    "剧情": {"primary": ["mystery", "emotional"], "weights": {"mystery": 0.8, "emotional": 0.7, "excitement": 0.4}},
    "搞笑": {"primary": ["joy", "creative"], "weights": {"joy": 0.95, "creative": 0.6, "excitement": 0.4}},
    "幽默": {"primary": ["joy", "creative"], "weights": {"joy": 0.9, "creative": 0.6, "excitement": 0.4}},
    "黑暗": {"primary": ["mystery", "fear"], "weights": {"mystery": 0.8, "fear": 0.7, "challenge": 0.5}},
    "恐怖生存": {"primary": ["fear", "challenge"], "weights": {"fear": 0.95, "challenge": 0.85, "mystery": 0.6, "excitement": 0.4}},
    "硬核": {"primary": ["challenge", "excitement"], "weights": {"challenge": 0.95, "excitement": 0.7, "competitive": 0.5}},
    "PvP": {"primary": ["competitive", "excitement"], "weights": {"competitive": 0.9, "excitement": 0.8, "challenge": 0.6}},
    "PvE": {"primary": ["cooperative", "challenge"], "weights": {"cooperative": 0.8, "challenge": 0.7, "excitement": 0.5, "joy": 0.4}},
    "组队": {"primary": ["cooperative", "joy"], "weights": {"cooperative": 0.9, "joy": 0.7, "challenge": 0.4}},
    "分屏": {"primary": ["cooperative", "joy"], "weights": {"cooperative": 0.8, "joy": 0.7, "competitive": 0.4}},
    "家庭友好": {"primary": ["joy", "peaceful"], "weights": {"joy": 0.9, "peaceful": 0.8, "creative": 0.5}},
    "儿童友好": {"primary": ["joy", "peaceful"], "weights": {"joy": 0.9, "peaceful": 0.8, "creative": 0.5, "educational": 0.4}},
    "教育": {"primary": ["peaceful", "creative"], "weights": {"peaceful": 0.8, "creative": 0.7, "joy": 0.5}},
    "实验性": {"primary": ["creative", "mystery"], "weights": {"creative": 0.9, "mystery": 0.8, "emotional": 0.5, "peaceful": 0.4}},
    "独立精品": {"primary": ["creative", "emotional"], "weights": {"creative": 0.9, "emotional": 0.7, "mystery": 0.5, "joy": 0.4}},
    "小众": {"primary": ["mystery", "creative"], "weights": {"mystery": 0.7, "creative": 0.7, "nostalgia": 0.4, "joy": 0.4}},
    "精神续作": {"primary": ["nostalgia", "excitement"], "weights": {"nostalgia": 0.8, "excitement": 0.7, "mystery": 0.5, "challenge": 0.4}},
    "重制版": {"primary": ["nostalgia", "excitement"], "weights": {"nostalgia": 0.9, "excitement": 0.7, "joy": 0.5, "challenge": 0.4}},
    "高清重制": {"primary": ["nostalgia", "excitement"], "weights": {"nostalgia": 0.9, "excitement": 0.7, "joy": 0.5}},
    "永不过时": {"primary": ["nostalgia", "joy"], "weights": {"nostalgia": 0.9, "joy": 0.8, "peaceful": 0.5}},
    "永恒经典": {"primary": ["nostalgia", "joy"], "weights": {"nostalgia": 0.95, "joy": 0.8, "peaceful": 0.5}},
    "粉丝最爱": {"primary": ["joy", "nostalgia"], "weights": {"joy": 0.85, "nostalgia": 0.8, "creative": 0.4}},
    "粉丝向": {"primary": ["joy", "nostalgia"], "weights": {"joy": 0.8, "nostalgia": 0.7, "emotional": 0.5}},
    "mod": {"primary": ["creative", "joy"], "weights": {"creative": 0.9, "joy": 0.7, "nostalgia": 0.5}},
    "模组": {"primary": ["creative", "joy"], "weights": {"creative": 0.9, "joy": 0.7, "nostalgia": 0.5}},
    "自定义": {"primary": ["creative", "peaceful"], "weights": {"creative": 0.85, "peaceful": 0.7, "joy": 0.5}},
    "关卡编辑器": {"primary": ["creative", "peaceful"], "weights": {"creative": 0.9, "peaceful": 0.6, "challenge": 0.4}},
    "地图编辑器": {"primary": ["creative", "peaceful"], "weights": {"creative": 0.9, "peaceful": 0.6, "challenge": 0.4}},
    "程序生成地图": {"primary": ["mystery", "excitement"], "weights": {"mystery": 0.8, "excitement": 0.7, "challenge": 0.5, "creative": 0.4}},
    "随机生成": {"primary": ["mystery", "excitement"], "weights": {"mystery": 0.8, "excitement": 0.7, "challenge": 0.4}},
    "永久死亡": {"primary": ["challenge", "excitement"], "weights": {"challenge": 0.95, "excitement": 0.8, "fear": 0.4, "mystery": 0.4}},
    "Boss Rush": {"primary": ["challenge", "excitement"], "weights": {"challenge": 0.95, "excitement": 0.85, "competitive": 0.4}},
    "Boss战": {"primary": ["challenge", "excitement"], "weights": {"challenge": 0.9, "excitement": 0.8, "competitive": 0.4}},
    "快节奏": {"primary": ["excitement", "challenge"], "weights": {"excitement": 0.9, "challenge": 0.8, "competitive": 0.5}},
    "慢节奏": {"primary": ["peaceful", "joy"], "weights": {"peaceful": 0.9, "joy": 0.7, "creative": 0.5}},
    "实时": {"primary": ["excitement", "challenge"], "weights": {"excitement": 0.85, "challenge": 0.8, "competitive": 0.5}},
    "即时": {"primary": ["excitement", "challenge"], "weights": {"excitement": 0.85, "challenge": 0.8, "strategy": 0.6}},
    "线性": {"primary": ["mystery", "emotional"], "weights": {"mystery": 0.8, "emotional": 0.7, "excitement": 0.4}},
    "分支剧情": {"primary": ["mystery", "creative"], "weights": {"mystery": 0.85, "creative": 0.7, "emotional": 0.5}},
    "多结局": {"primary": ["mystery", "emotional"], "weights": {"mystery": 0.85, "emotional": 0.7, "creative": 0.5}},
    "剧情导向": {"primary": ["mystery", "emotional"], "weights": {"mystery": 0.85, "emotional": 0.8, "peaceful": 0.4}},
    "角色驱动": {"primary": ["emotional", "mystery"], "weights": {"emotional": 0.8, "mystery": 0.7, "joy": 0.4}},
    "选择影响剧情": {"primary": ["mystery", "emotional"], "weights": {"mystery": 0.9, "emotional": 0.8, "creative": 0.5}},
    "恋爱": {"primary": ["emotional", "joy"], "weights": {"emotional": 0.9, "joy": 0.8, "peaceful": 0.5}},
    "友情": {"primary": ["emotional", "joy"], "weights": {"emotional": 0.8, "joy": 0.7, "cooperative": 0.4}},
    "悲剧": {"primary": ["emotional", "mystery"], "weights": {"emotional": 0.9, "mystery": 0.7, "fear": 0.3}},
    "喜剧": {"primary": ["joy", "creative"], "weights": {"joy": 0.95, "creative": 0.5, "emotional": 0.4}},
    "戏剧性": {"primary": ["emotional", "mystery"], "weights": {"emotional": 0.85, "mystery": 0.7, "excitement": 0.4}},
    "史诗": {"primary": ["excitement", "mystery"], "weights": {"excitement": 0.9, "mystery": 0.8, "emotional": 0.5}},
    "感人": {"primary": ["emotional", "nostalgia"], "weights": {"emotional": 0.9, "nostalgia": 0.7, "joy": 0.5}},
    "励志": {"primary": ["emotional", "excitement"], "weights": {"emotional": 0.8, "excitement": 0.7, "joy": 0.5}},
    "哲学": {"primary": ["mystery", "emotional"], "weights": {"mystery": 0.85, "emotional": 0.7, "peaceful": 0.5}},
    "深刻": {"primary": ["mystery", "emotional"], "weights": {"mystery": 0.8, "emotional": 0.7, "creative": 0.5}},
}

def analyze_game_emotions(game: Dict[str, Any]) -> List[Dict[str, Any]]:
    genres = game.get('genres', [])
    if not isinstance(genres, list):
        genres = []
    
    title = game.get('title', '')
    description = game.get('description', '')
    
    emotion_scores: Dict[str, float] = {}
    
    for genre in genres:
        genre_lower = genre.lower().strip()
        
        matched = False
        for map_genre, emotion_data in GENRE_EMOTION_MAP.items():
            if genre_lower == map_genre.lower() or map_genre.lower() in genre_lower:
                weights = emotion_data.get('weights', {})
                for emotion, weight in weights.items():
                    if emotion in EMOTION_DEFINITIONS:
                        if emotion in emotion_scores:
                            emotion_scores[emotion] += weight
                        else:
                            emotion_scores[emotion] = weight
                matched = True
                break
        
        if not matched:
            for map_genre, emotion_data in GENRE_EMOTION_MAP.items():
                if genre_lower in map_genre.lower():
                    weights = emotion_data.get('weights', {})
                    for emotion, weight in weights.items():
                        if emotion in EMOTION_DEFINITIONS:
                            if emotion in emotion_scores:
                                emotion_scores[emotion] += weight * 0.8
                            else:
                                emotion_scores[emotion] = weight * 0.8
                    break
    
    all_text = f"{title} {description}".lower()
    
    keyword_hints = {
        'excitement': ['刺激', '精彩', '紧张', '热血', '激烈', 'exciting', 'thrilling', 'intense'],
        'joy': ['有趣', '好玩', '开心', '愉快', 'fun', 'enjoy', 'happy'],
        'challenge': ['困难', '挑战', '硬核', '高难度', 'difficult', 'hard', 'challenging'],
        'fear': ['恐怖', '惊悚', '吓人', '害怕', 'horror', 'scary', 'frightening'],
        'peaceful': ['放松', '休闲', '平静', '舒缓', 'relaxing', 'peaceful', 'calm'],
        'mystery': ['神秘', '探索', '解谜', '发现', 'mystery', 'explore', 'discover'],
        'competitive': ['竞技', '对战', '竞争', '排名', 'competitive', 'rank', 'battle'],
        'cooperative': ['合作', '组队', '多人', '朋友', 'cooperative', 'team', 'friends'],
        'creative': ['创造', '建造', '设计', '创意', 'creative', 'build', 'design'],
        'nostalgia': ['经典', '怀旧', '复古', '像素', 'classic', 'retro', 'pixel']
    }
    
    for emotion, keywords in keyword_hints.items():
        if emotion in EMOTION_DEFINITIONS:
            for keyword in keywords:
                if keyword in all_text:
                    if emotion in emotion_scores:
                        emotion_scores[emotion] += 0.3
                    else:
                        emotion_scores[emotion] = 0.3
                    break
    
    if not emotion_scores:
        emotion_scores = {'excitement': 0.5, 'mystery': 0.5}
    
    max_score = max(emotion_scores.values()) if emotion_scores else 1.0
    normalized_scores = {
        emotion: min(1.0, score / max_score) 
        for emotion, score in emotion_scores.items()
        if emotion in EMOTION_DEFINITIONS
    }
    
    sorted_emotions = sorted(
        normalized_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )
    
    result = []
    for emotion, score in sorted_emotions[:5]:
        if score > 0.1:
            emotion_info = EMOTION_DEFINITIONS[emotion]
            result.append({
                'emotion_id': emotion,
                'emoji': emotion_info['emoji'],
                'name': emotion_info['name'],
                'description': emotion_info['description'],
                'color': emotion_info['color'],
                'score': round(score, 2)
            })
    
    return result

def get_emotion_by_id(emotion_id: str) -> Optional[Dict[str, Any]]:
    if emotion_id in EMOTION_DEFINITIONS:
        return EMOTION_DEFINITIONS[emotion_id].copy()
    return None

def get_all_emotions() -> List[Dict[str, Any]]:
    return [
        {'emotion_id': eid, **info}
        for eid, info in EMOTION_DEFINITIONS.items()
    ]
