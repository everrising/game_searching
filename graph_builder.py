from typing import List, Dict, Any, Set, Tuple
import networkx as nx
import logging
from datetime import datetime
import hashlib

logger = logging.getLogger(__name__)

GENRE_KEYWORDS = {
    '动作': ['动作', 'action', 'act', '战斗', '打击', '格斗', '打斗', '战士', '刺客', '忍者', '武士', 'warrior', 'ninja', 'samurai'],
    '冒险': ['冒险', 'adventure', '探险', '探索', 'journey', 'quest', '旅程', '解谜', 'puzzle'],
    '角色扮演': ['角色扮演', 'rpg', 'role', '养成', '幻想', 'fantasy', '史诗', '英雄', '角色', '传说', 'saga'],
    '射击': ['射击', 'shooter', 'fps', 'tps', '枪战', '打枪', '狙击', '枪', '第一人称', '第三人称'],
    '策略': ['策略', '战棋', '战略', 'strategy', '战术', '塔防', 'defense', '计谋', '回合制', 'turn-based', 'slg'],
    '模拟': ['模拟', 'sim', '经营', '建造', 'city', '农场', '工厂', '生活', '养成', 'construction'],
    '体育': ['体育', 'sport', '足球', '篮球', '网球', '运动', '竞技'],
    '竞速': ['竞速', '赛车', 'racing', '速度', '驾驶', 'race'],
    '解谜': ['解谜', '益智', 'puzzle', '解密', '推理', '悬疑'],
    '休闲': ['休闲', 'casual', '放松', '轻松', '放置', 'idle', '解压'],
    '恐怖': ['恐怖', 'horror', '惊悚', 'scary', '生存', 'survival', '丧尸', '僵尸', '幽灵', '鬼', '吓人'],
    '生存': ['生存', '生存游戏', 'survival', '活下去'],
    '开放世界': ['开放世界', '开放', 'open world', '沙盒', 'sandbox', '自由', '无缝'],
    '独立游戏': ['独立', '独立游戏', 'indie', '小众', '创意', '像素', '复古'],
    '多人': ['多人', 'multiplayer', '联机', '合作', 'coop', '对战', '竞技', '组队', '朋友'],
    '单人': ['单人', '单机', 'single', '离线'],
    '奇幻': ['奇幻', 'fantasy', '魔法', '魔幻', '史诗'],
    '科幻': ['科幻', 'sci-fi', 'scifi', 'science fiction', '未来', '太空', '赛博'],
    '历史': ['历史', 'historical', '古代', '中世纪', '战争', '二战', '三国'],
    '音乐': ['音乐', 'music', '节奏', '音游'],
    '卡牌': ['卡牌', 'card', 'deck', '牌组'],
    '塔防': ['塔防', 'tower defense', '防御'],
    '格斗': ['格斗', 'fighting', '对战', '拳皇', '街霸'],
    '像素': ['像素', 'pixel', '复古', '8位', '16位'],
    '回合制': ['回合制', 'turn-based', '回合'],
    '沙盒': ['沙盒', 'sandbox', '创造', '自由'],
    '合作': ['合作', 'coop', 'co-op', '多人合作', '联机合作'],
    '竞技': ['竞技', 'competitive', '电竞', 'esports', '排位'],
}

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
    '科幻': '#3498DB',
    '历史': '#D35400',
    '音乐': '#E91E63',
    '像素': '#95A5A6',
    '回合制': '#2980B9',
    '沙盒': '#16A085',
    '合作': '#27AE60',
    '竞技': '#C0392B',
}

DEFAULT_GENRE_COLOR = '#667eea'

GAME_NODE_SIZE_BASE = 20
GENRE_NODE_SIZE_BASE = 40

def infer_genres_from_game(game: Dict[str, Any]) -> List[str]:
    inferred = set()
    
    title = game.get('title', '').lower()
    description = game.get('description', '').lower()
    all_text = f"{title} {description}"
    
    for genre, keywords in GENRE_KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in all_text:
                inferred.add(genre)
                break
    
    if not inferred:
        if '刺客' in title or '信条' in title:
            inferred.update(['动作', '冒险', '开放世界'])
        elif '赛博朋克' in title:
            inferred.update(['角色扮演', '开放世界', '动作', '科幻'])
        elif '霍格沃茨' in title or '哈利波特' in title:
            inferred.update(['动作', '冒险', '角色扮演', '奇幻'])
        elif '艾尔登法环' in title or '黑暗之魂' in title:
            inferred.update(['动作', '角色扮演', '开放世界', '奇幻'])
        elif '博德之门' in title:
            inferred.update(['角色扮演', '回合制', '奇幻'])
        elif 'GTA' in title or '侠盗' in title:
            inferred.update(['动作', '冒险', '开放世界'])
        elif '巫师' in title or '赛博' in title:
            inferred.update(['角色扮演', '开放世界', '动作'])
        elif '上古卷轴' in title:
            inferred.update(['角色扮演', '开放世界', '奇幻'])
        elif '塞尔达' in title:
            inferred.update(['动作', '冒险', '开放世界', '奇幻'])
        elif '马里奥' in title:
            inferred.update(['动作', '冒险', '平台跳跃'])
        elif '使命召唤' in title or 'COD' in title:
            inferred.update(['射击', '动作', '多人'])
        elif '战地' in title or 'Battlefield' in title:
            inferred.update(['射击', '动作', '多人'])
        elif 'FIFA' in title or '足球' in title:
            inferred.update(['体育', '竞技', '多人'])
        elif 'NBA' in title or '篮球' in title:
            inferred.update(['体育', '竞技', '多人'])
        elif '极品飞车' in title or 'Need for Speed' in title:
            inferred.update(['竞速', '动作'])
        elif '模拟人生' in title or 'Sims' in title:
            inferred.update(['模拟', '生活', '休闲'])
        elif '文明' in title or 'Civilization' in title:
            inferred.update(['策略', '回合制', '历史'])
        elif '王国风云' in title or 'Crusader Kings' in title:
            inferred.update(['策略', '模拟', '历史'])
        elif '我的世界' in title or 'Minecraft' in title:
            inferred.update(['沙盒', '开放世界', '生存', '创造', '多人'])
        elif '泰拉瑞亚' in title or 'Terraria' in title:
            inferred.update(['沙盒', '开放世界', '生存', '动作', '冒险'])
        elif '星露谷物语' in title or 'Stardew' in title:
            inferred.update(['模拟', '经营', '休闲', '农场'])
        elif '生化危机' in title or 'Resident Evil' in title:
            inferred.update(['恐怖', '生存', '动作', '射击'])
        elif '寂静岭' in title or 'Silent Hill' in title:
            inferred.update(['恐怖', '生存', '解谜', '心理恐怖'])
        elif '黑暗欺骗' in title:
            inferred.update(['恐怖', '动作', '解谜'])
        elif '逃生' in title or 'Outlast' in title:
            inferred.update(['恐怖', '生存', '第一人称'])
        elif '只狼' in title or 'Sekiro' in title:
            inferred.update(['动作', '冒险', '角色扮演', '武士', '历史'])
        elif '仁王' in title or 'Nioh' in title:
            inferred.update(['动作', '角色扮演', '历史', '武士'])
        elif '对马岛' in title:
            inferred.update(['动作', '冒险', '开放世界', '历史', '武士'])
        elif '战神' in title or 'God of War' in title:
            inferred.update(['动作', '冒险', '角色扮演', '神话'])
        elif '最后生还者' in title or 'Last of Us' in title:
            inferred.update(['动作', '冒险', '生存', '剧情', '第三人称'])
        elif '神秘海域' in title or 'Uncharted' in title:
            inferred.update(['动作', '冒险', '解谜', '第三人称'])
        elif '古墓丽影' in title or 'Tomb Raider' in title:
            inferred.update(['动作', '冒险', '解谜', '第三人称'])
        elif '底特律' in title or 'Detroit' in title:
            inferred.update(['冒险', '互动电影', '剧情', '选择取向'])
        elif '死亡搁浅' in title or 'Death Stranding' in title:
            inferred.update(['动作', '冒险', '开放世界', '剧情', '科幻'])
        elif '合金装备' in title or 'Metal Gear' in title:
            inferred.update(['动作', '冒险', '潜行', '战术', '射击'])
        elif '合金弹头' in title:
            inferred.update(['动作', '射击', '横版', '街机'])
        elif '拳皇' in title or 'KOF' in title:
            inferred.update(['格斗', '动作', '竞技', '多人'])
        elif '街霸' in title or 'Street Fighter' in title:
            inferred.update(['格斗', '动作', '竞技', '多人'])
        elif '真人快打' in title or 'Mortal Kombat' in title:
            inferred.update(['格斗', '动作', '竞技', '多人', '暴力'])
        elif '英雄联盟' in title or 'LOL' in title or 'League' in title:
            inferred.update(['MOBA', '策略', '动作', '竞技', '多人'])
        elif 'DOTA' in title or '刀塔' in title:
            inferred.update(['MOBA', '策略', '动作', '竞技', '多人'])
        elif '王者荣耀' in title:
            inferred.update(['MOBA', '策略', '动作', '竞技', '多人', '手游'])
        elif 'CS' in title or '反恐精英' in title or 'Counter-Strike' in title:
            inferred.update(['射击', 'FPS', '竞技', '多人', '战术'])
        elif '守望先锋' in title or 'Overwatch' in title:
            inferred.update(['射击', 'FPS', '团队', '竞技', '多人'])
        elif '彩虹六号' in title or 'Rainbow Six' in title:
            inferred.update(['射击', 'FPS', '战术', '竞技', '多人', '策略'])
        elif '全境封锁' in title or 'Division' in title:
            inferred.update(['射击', 'TPS', '动作', '角色扮演', '多人', '开放世界'])
        elif '命运' in title or 'Destiny' in title:
            inferred.update(['射击', 'FPS', '动作', '角色扮演', '多人', '科幻'])
        elif '无主之地' in title or 'Borderlands' in title:
            inferred.update(['射击', 'FPS', '动作', '角色扮演', '多人', '搞笑'])
        elif '德军总部' in title or 'Wolfenstein' in title:
            inferred.update(['射击', 'FPS', '动作', '历史', '二战'])
        elif 'DOOM' in title or '毁灭战士' in title:
            inferred.update(['射击', 'FPS', '动作', '恐怖', '快节奏'])
        elif '半衰期' in title or 'Half-Life' in title:
            inferred.update(['射击', 'FPS', '动作', '解谜', '科幻'])
        elif '传送门' in title or 'Portal' in title:
            inferred.update(['解谜', '第一人称', '科幻', '剧情'])
        elif '饥荒' in title or 'Don\'t Starve' in title:
            inferred.update(['生存', '开放世界', '沙盒', '合作', '多人'])
        elif '缺氧' in title or 'Oxygen Not Included' in title:
            inferred.update(['生存', '模拟', '策略', '管理', '科幻'])
        elif '深海迷航' in title or 'Subnautica' in title:
            inferred.update(['生存', '开放世界', '探索', '建造', '科幻'])
        elif '森林' in title or 'Forest' in title:
            inferred.update(['生存', '开放世界', '建造', '恐怖', '合作'])
        elif '绿色地狱' in title or 'Green Hell' in title:
            inferred.update(['生存', '开放世界', '模拟', '探索'])
        elif '漫漫长夜' in title or 'Long Dark' in title:
            inferred.update(['生存', '模拟', '探索', '第一人称'])
        elif '星战前夜' in title or 'EVE' in title:
            inferred.update(['MMORPG', '角色扮演', '策略', '多人', '科幻'])
        elif '最终幻想' in title or 'Final Fantasy' in title:
            inferred.update(['角色扮演', '奇幻', '剧情', '回合制', '日式RPG'])
        elif '勇者斗恶龙' in title or 'Dragon Quest' in title:
            inferred.update(['角色扮演', '奇幻', '回合制', '日式RPG'])
        elif '女神异闻录' in title or 'Persona' in title:
            inferred.update(['角色扮演', '回合制', '剧情', '模拟', '日式RPG'])
        elif '精灵宝可梦' in title or 'Pokemon' in title or '口袋妖怪' in title:
            inferred.update(['角色扮演', '回合制', '收集', '养成', '多人'])
        elif '怪物猎人' in title or 'Monster Hunter' in title:
            inferred.update(['动作', '角色扮演', '合作', '多人', '狩猎'])
        elif '黑暗之魂' in title or 'Dark Souls' in title:
            inferred.update(['动作', '角色扮演', '奇幻', '困难', '魂系'])
        elif '血源诅咒' in title or 'Bloodborne' in title:
            inferred.update(['动作', '角色扮演', '哥特', '恐怖', '魂系'])
        elif '空洞骑士' in title or 'Hollow Knight' in title:
            inferred.update(['动作', '冒险', '平台跳跃', '独立', '银河城'])
        elif '蔚蓝' in title or 'Celeste' in title:
            inferred.update(['平台跳跃', '独立', '像素', '剧情'])
        elif '死亡细胞' in title or 'Dead Cells' in title:
            inferred.update(['动作', 'roguelike', '平台跳跃', '独立', '像素'])
        elif '哈迪斯' in title or 'Hades' in title:
            inferred.update(['动作', 'roguelike', '角色扮演', '独立', '神话'])
        elif '杀戮尖塔' in title or 'Slay the Spire' in title:
            inferred.update(['策略', '卡牌', 'roguelike', '独立', '回合制'])
        elif '文明' in title or 'Civilization' in title:
            inferred.update(['策略', '回合制', '历史', '4X', '模拟'])
        elif '全面战争' in title or 'Total War' in title:
            inferred.update(['策略', '回合制', '即时战略', '历史', '战争'])
        elif '英雄连' in title or 'Company of Heroes' in title:
            inferred.update(['即时战略', '策略', '二战', '战争'])
        elif '帝国时代' in title or 'Age of Empires' in title:
            inferred.update(['即时战略', '策略', '历史', '建造'])
        elif '星际争霸' in title or 'StarCraft' in title:
            inferred.update(['即时战略', '策略', '科幻', '竞技', '多人'])
        elif '魔兽争霸' in title or 'Warcraft' in title:
            inferred.update(['即时战略', '策略', '奇幻', '多人'])
        elif '命令与征服' in title or 'Command & Conquer' in title:
            inferred.update(['即时战略', '策略', '科幻', '战争'])
        elif '模拟城市' in title or 'SimCity' in title:
            inferred.update(['模拟', '建造', '经营', '管理', '城市'])
        elif '天际线' in title or 'Cities: Skylines' in title:
            inferred.update(['模拟', '建造', '经营', '管理', '城市'])
        elif '纪元' in title or 'Anno' in title:
            inferred.update(['模拟', '策略', '建造', '经营', '历史'])
        elif '海岛大亨' in title or 'Tropico' in title:
            inferred.update(['模拟', '经营', '策略', '管理', '政治'])
        elif '双点医院' in title or 'Two Point' in title:
            inferred.update(['模拟', '经营', '策略', '管理', '幽默'])
        elif '牧场物语' in title or 'Story of Seasons' in title:
            inferred.update(['模拟', '经营', '农场', '生活', '休闲'])
        elif '符文工房' in title or 'Rune Factory' in title:
            inferred.update(['模拟', '角色扮演', '农场', '动作', '奇幻'])
        elif '动物森友会' in title or 'Animal Crossing' in title:
            inferred.update(['模拟', '生活', '社交', '休闲', '多人'])
        elif '星露谷物语' in title or 'Stardew Valley' in title:
            inferred.update(['模拟', '经营', '农场', '生活', '角色扮演', '独立'])
        elif '过山车之星' in title or 'Planet Coaster' in title:
            inferred.update(['模拟', '建造', '经营', '管理', '主题公园'])
        elif '动物园之星' in title or 'Planet Zoo' in title:
            inferred.update(['模拟', '建造', '经营', '管理', '动物'])
        elif '欧洲卡车模拟' in title or 'Euro Truck' in title:
            inferred.update(['模拟', '驾驶', '开放世界', '第一人称'])
        elif '美国卡车模拟' in title or 'American Truck' in title:
            inferred.update(['模拟', '驾驶', '开放世界', '第一人称'])
        elif '微软模拟飞行' in title or 'Flight Simulator' in title:
            inferred.update(['模拟', '飞行', '开放世界', '第一人称'])
        elif 'F1' in title or '一级方程式' in title:
            inferred.update(['竞速', '模拟', '驾驶', '竞技', '多人'])
        elif '极限竞速' in title or 'Forza' in title:
            inferred.update(['竞速', '模拟', '开放世界', '驾驶', '多人'])
        elif 'GT赛车' in title or 'Gran Turismo' in title:
            inferred.update(['竞速', '模拟', '驾驶', '竞技'])
        elif '极品飞车' in title or 'Need for Speed' in title:
            inferred.update(['竞速', '动作', '开放世界', '驾驶', '多人'])
        elif '尘埃' in title or 'Dirt' in title:
            inferred.update(['竞速', '越野', '驾驶', '模拟'])
        elif '极限竞速地平线' in title or 'Forza Horizon' in title:
            inferred.update(['竞速', '开放世界', '驾驶', '模拟', '多人'])
        elif 'GTA' in title or 'Grand Theft Auto' in title or '侠盗猎车手' in title:
            inferred.update(['动作', '冒险', '开放世界', '犯罪', '第三人称', '多人'])
        elif '黑道圣徒' in title or 'Saints Row' in title:
            inferred.update(['动作', '冒险', '开放世界', '犯罪', '搞笑', '第三人称'])
        elif '黑手党' in title or 'Mafia' in title:
            inferred.update(['动作', '冒险', '开放世界', '犯罪', '第三人称', '剧情'])
        elif '看门狗' in title or 'Watch Dogs' in title:
            inferred.update(['动作', '冒险', '开放世界', '黑客', '第三人称', '科幻'])
        elif '声名狼藉' in title or 'Infamous' in title:
            inferred.update(['动作', '冒险', '开放世界', '超能力', '第三人称'])
        elif '正当防卫' in title or 'Just Cause' in title:
            inferred.update(['动作', '冒险', '开放世界', '沙盒', '第三人称', '破坏'])
        elif '孤岛惊魂' in title or 'Far Cry' in title:
            inferred.update(['动作', '冒险', '开放世界', 'FPS', '第一人称', '生存'])
        elif '刺客信条' in title or 'Assassin\'s Creed' in title:
            inferred.update(['动作', '冒险', '开放世界', '历史', '第三人称', '潜行者'])
        elif '波斯王子' in title or 'Prince of Persia' in title:
            inferred.update(['动作', '冒险', '平台跳跃', '解谜', '奇幻'])
        elif '细胞分裂' in title or 'Splinter Cell' in title:
            inferred.update(['动作', '冒险', '潜行', '战术', '第三人称'])
        elif '杀手' in title or 'Hitman' in title:
            inferred.update(['动作', '冒险', '潜行', '策略', '第三人称', '暗杀'])
        elif '合金装备' in title or 'Metal Gear' in title:
            inferred.update(['动作', '冒险', '潜行', '战术', 'FPS', '剧情'])
        elif '量子破碎' in title or 'Quantum Break' in title:
            inferred.update(['动作', '冒险', '第三人称', '科幻', '剧情', '时间操控'])
        elif '控制' in title or 'Control' in title:
            inferred.update(['动作', '冒险', '第三人称', '超能力', '科幻', '剧情'])
        elif '心灵杀手' in title or 'Alan Wake' in title:
            inferred.update(['动作', '冒险', '第三人称', '恐怖', '剧情', '心理惊悚'])
        elif '马克思佩恩' in title or 'Max Payne' in title:
            inferred.update(['动作', 'TPS', '第三人称', '剧情', '子弹时间'])
        elif '除暴战警' in title or 'Crackdown' in title:
            inferred.update(['动作', '冒险', '开放世界', 'FPS', '第一人称', '超能力'])
        elif '日落过载' in title or 'Sunset Overdrive' in title:
            inferred.update(['动作', '冒险', '开放世界', 'FPS', '第一人称', '搞笑', '快节奏'])
        elif '腐烂国度' in title or 'State of Decay' in title:
            inferred.update(['动作', '冒险', '开放世界', '生存', '第三人称', '丧尸'])
        elif '末日准备狂' in title or 'Prepper' in title:
            inferred.update(['模拟', '生存', '策略', '建造', '末日'])
        elif 'This War of Mine' in title or '这是我的战争' in title:
            inferred.update(['生存', '策略', '模拟', '剧情', '战争', '资源管理'])
        elif 'Frostpunk' in title or '冰汽时代' in title:
            inferred.update(['生存', '策略', '模拟', '建造', '管理', '末日'])
        elif 'Surviving Mars' in title or '火星求生' in title:
            inferred.update(['生存', '策略', '模拟', '建造', '管理', '科幻'])
        elif 'Cities: Skylines' in title or '城市天际线' in title:
            inferred.update(['模拟', '建造', '经营', '管理', '城市规划'])
        elif 'Prison Architect' in title or '监狱建筑师' in title:
            inferred.update(['模拟', '策略', '建造', '管理', '监狱'])
        elif 'RimWorld' in title or '边缘世界' in title:
            inferred.update(['模拟', '策略', '生存', '建造', '管理', '科幻', '独立'])
        elif 'Dwarf Fortress' in title or '矮人要塞' in title:
            inferred.update(['模拟', '策略', '建造', '管理', '独立', '像素', 'roguelike'])
        elif 'Project Zomboid' in title or '僵尸毁灭工程' in title:
            inferred.update(['生存', '模拟', '开放世界', '丧尸', '独立', '硬核'])
        elif 'Valheim' in title or '英灵神殿' in title:
            inferred.update(['生存', '开放世界', '沙盒', '合作', '多人', '奇幻', '维京'])
        elif 'Rust' in title or '腐蚀' in title:
            inferred.update(['生存', '开放世界', '沙盒', '多人', 'PvP', '建造'])
        elif 'Ark' in title or '方舟' in title:
            inferred.update(['生存', '开放世界', '沙盒', '多人', '恐龙', '科幻', '建造'])
        elif 'Conan Exiles' in title or '流放者柯南' in title:
            inferred.update(['生存', '开放世界', '沙盒', '多人', '奇幻', '建造', '野蛮人'])
        elif '7 Days to Die' in title or '七日杀' in title:
            inferred.update(['生存', '开放世界', '沙盒', '丧尸', '建造', '塔防', '多人'])
        elif 'No Man\'s Sky' in title or '无人深空' in title:
            inferred.update(['生存', '开放世界', '沙盒', '探索', '科幻', '太空', '第一人称'])
        elif 'The Forest' in title or '森林' in title:
            inferred.update(['生存', '开放世界', '建造', '恐怖', '合作', '第一人称'])
        elif 'Sons of the Forest' in title or '森林之子' in title:
            inferred.update(['生存', '开放世界', '建造', '恐怖', '合作', '第一人称', 'AI伙伴'])
        elif 'Stranded Deep' in title or '深海搁浅' in title:
            inferred.update(['生存', '开放世界', '探索', '建造', '第一人称', '海岛'])
        elif 'The Long Dark' in title or '漫漫长夜' in title:
            inferred.update(['生存', '模拟', '探索', '第一人称', '硬核', '冬季'])
        elif 'SCUM' in title or '人渣' in title:
            inferred.update(['生存', '开放世界', '沙盒', '多人', '硬核', '模拟'])
        elif 'DayZ' in title or '僵尸末日' in title:
            inferred.update(['生存', '开放世界', '沙盒', '多人', '丧尸', '硬核', 'PvP'])
        elif 'H1Z1' in title:
            inferred.update(['生存', '开放世界', '沙盒', '多人', '丧尸', 'PvP', '大逃杀'])
        elif 'Escape from Tarkov' in title or '逃离塔科夫' in title:
            inferred.update(['生存', 'FPS', '第一人称', '硬核', '战术', '射击', '多人'])
        elif 'Call of Duty' in title or '使命召唤' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '多人', '竞技'])
        elif 'Battlefield' in title or '战地' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '多人', '战争', '破坏'])
        elif 'Medal of Honor' in title or '荣誉勋章' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '战争', '历史', '二战'])
        elif 'Titanfall' in title or '泰坦陨落' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '多人', '科幻', '机甲'])
        elif 'Apex Legends' in title or 'Apex英雄' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '多人', '竞技', '大逃杀', '科幻'])
        elif 'Valorant' in title or '无畏契约' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '多人', '竞技', '战术', '超能力'])
        elif 'PUBG' in title or '绝地求生' in title or 'PlayerUnknown' in title:
            inferred.update(['射击', 'TPS', '第三人称', '动作', '多人', '竞技', '大逃杀', '战术'])
        elif 'Fortnite' in title or '堡垒之夜' in title:
            inferred.update(['射击', 'TPS', '第三人称', '动作', '多人', '竞技', '大逃杀', '建造', '沙盒'])
        elif 'Warzone' in title or '战区' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '多人', '竞技', '大逃杀'])
        elif 'Halo' in title or '光环' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '多人', '竞技', '科幻', '剧情'])
        elif 'Gears of War' in title or '战争机器' in title:
            inferred.update(['射击', 'TPS', '第三人称', '动作', '多人', '合作', '科幻'])
        elif 'Unreal Tournament' in title or '虚幻竞技场' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '多人', '竞技', '快节奏'])
        elif 'Quake' in title or '雷神之锤' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '多人', '竞技', '快节奏', '经典'])
        elif 'Doom' in title or '毁灭战士' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '恐怖', '快节奏', '暴力'])
        elif 'Wolfenstein' in title or '德军总部' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '剧情', '历史', '二战'])
        elif 'Prey' in title or '掠食' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '科幻', '剧情', '沉浸式模拟'])
        elif 'Dishonored' in title or '耻辱' in title:
            inferred.update(['动作', '冒险', '潜行', '第一人称', '超能力', '剧情', '沉浸式模拟'])
        elif 'Deus Ex' in title or '杀出重围' in title:
            inferred.update(['动作', '冒险', 'FPS', '第一人称', 'RPG', '科幻', '剧情', '沉浸式模拟'])
        elif 'System Shock' in title or '网络奇兵' in title:
            inferred.update(['动作', '冒险', 'FPS', '第一人称', '恐怖', '科幻', '剧情', '沉浸式模拟'])
        elif 'BioShock' in title or '生化奇兵' in title:
            inferred.update(['动作', '冒险', 'FPS', '第一人称', '剧情', '科幻', '超能力', '沉浸式模拟'])
        elif 'Half-Life' in title or '半衰期' in title:
            inferred.update(['射击', 'FPS', '第一人称', '动作', '剧情', '科幻', '解谜'])
        elif 'Portal' in title or '传送门' in title:
            inferred.update(['解谜', '第一人称', '科幻', '剧情', '益智'])
        elif 'The Witness' in title or '见证者' in title:
            inferred.update(['解谜', '第一人称', '开放世界', '益智', '独立'])
        elif 'Firewatch' in title or '看火人' in title:
            inferred.update(['冒险', '第一人称', '剧情', '探索', '独立'])
        elif 'What Remains of Edith Finch' in title or '艾迪芬奇的记忆' in title:
            inferred.update(['冒险', '第一人称', '剧情', '探索', '独立', '互动故事'])
        elif 'Gone Home' in title or '到家' in title:
            inferred.update(['冒险', '第一人称', '剧情', '探索', '独立', '互动故事', '步行模拟'])
        elif 'Dear Esther' in title or '亲爱的艾斯特' in title:
            inferred.update(['冒险', '第一人称', '剧情', '探索', '独立', '步行模拟', '文艺'])
        elif 'Outer Wilds' in title or '星际拓荒' in title:
            inferred.update(['冒险', '探索', '开放世界', '独立', '科幻', '时间循环', '剧情'])
        elif 'Journey' in title or '风之旅人' in title:
            inferred.update(['冒险', '探索', '独立', '艺术', '合作', '剧情', '第三人称'])
        elif 'Abzu' in title or '智慧之海' in title:
            inferred.update(['冒险', '探索', '独立', '艺术', '海洋', '第一人称', '剧情'])
        elif 'Gris' in title:
            inferred.update(['冒险', '平台跳跃', '独立', '艺术', '剧情', '2D', '情感'])
        elif 'Inside' in title or 'Inside' in title:
            inferred.update(['冒险', '平台跳跃', '独立', '解谜', '剧情', '2D', '恐怖', '黑暗'])
        elif 'Limbo' in title or '地狱边境' in title:
            inferred.update(['冒险', '平台跳跃', '独立', '解谜', '剧情', '2D', '恐怖', '黑暗', '黑白'])
        elif 'Little Nightmares' in title or '小小梦魇' in title:
            inferred.update(['冒险', '平台跳跃', '解谜', '恐怖', '剧情', '2D', '黑暗童话'])
        elif 'Cuphead' in title or '茶杯头' in title:
            inferred.update(['动作', '平台跳跃', '射击', '独立', '复古', '合作', '2D', '艺术'])
        elif 'Hollow Knight' in title or '空洞骑士' in title:
            inferred.update(['动作', '冒险', '平台跳跃', '独立', '银河城', '2D', '手绘', '剧情'])
        elif 'Ori and the Blind Forest' in title or '奥日与黑暗森林' in title:
            inferred.update(['动作', '冒险', '平台跳跃', '独立', '银河城', '2D', '艺术', '剧情'])
        elif 'Celeste' in title or '蔚蓝' in title:
            inferred.update(['平台跳跃', '独立', '像素', '剧情', '2D', '硬核', '情感'])
        elif 'Dead Cells' in title or '死亡细胞' in title:
            inferred.update(['动作', 'roguelike', '平台跳跃', '独立', '像素', '2D', '快节奏'])
        elif 'Hades' in title or '哈迪斯' in title:
            inferred.update(['动作', 'roguelike', '角色扮演', '独立', '神话', '剧情', '俯视角'])
        elif 'Slay the Spire' in title or '杀戮尖塔' in title:
            inferred.update(['策略', '卡牌', 'roguelike', '独立', '回合制', '卡牌构筑'])
        elif 'Stardew Valley' in title or '星露谷物语' in title:
            inferred.update(['模拟', '经营', '农场', '生活', '角色扮演', '独立', '像素', '2D', '休闲'])
        elif 'Terraria' in title or '泰拉瑞亚' in title:
            inferred.update(['沙盒', '开放世界', '生存', '动作', '冒险', '独立', '像素', '2D', '建造', '多人'])
        elif 'Minecraft' in title or '我的世界' in title:
            inferred.update(['沙盒', '开放世界', '生存', '创造', '建造', '多人', '像素', '3D', '教育'])
        elif 'Roblox' in title:
            inferred.update(['沙盒', '游戏创作平台', '多人', '社交', '独立游戏', '3D', '儿童友好'])
        elif 'Garry\'s Mod' in title or '盖瑞模组' in title:
            inferred.update(['沙盒', '物理模拟', '多人', '模组', '独立', 'FPS', '创意'])
        elif 'Counter-Strike' in title or 'CS' in title or '反恐精英' in title:
            inferred.update(['射击', 'FPS', '第一人称', '竞技', '多人', '战术', '电竞'])
        elif 'Team Fortress 2' in title or '军团要塞2' in title:
            inferred.update(['射击', 'FPS', '第一人称', '多人', '团队', '搞笑', '职业', '免费'])
        elif 'Left 4 Dead' in title or '求生之路' in title:
            inferred.update(['射击', 'FPS', '第一人称', '合作', '多人', '丧尸', '生存', '恐怖'])
        elif 'Back 4 Blood' in title or '喋血复仇' in title:
            inferred.update(['射击', 'FPS', '第一人称', '合作', '多人', '丧尸', '生存', '恐怖', '卡牌'])
        elif 'Payday' in title or '收获日' in title:
            inferred.update(['射击', 'FPS', '第一人称', '合作', '多人', '抢劫', '犯罪', '战术'])
        elif 'Deep Rock Galactic' in title or '深岩银河' in title:
            inferred.update(['射击', 'FPS', '第一人称', '合作', '多人', '挖矿', '科幻', '矮人', '程序生成'])
        elif 'Helldivers' in title or '绝地潜兵' in title:
            inferred.update(['射击', 'TPS', '第三人称', '合作', '多人', '科幻', '俯视角', '战术', '友军伤害'])
        elif 'It Takes Two' in title or '双人成行' in title:
            inferred.update(['动作', '冒险', '平台跳跃', '解谜', '合作', '多人', '剧情', '创意', '分屏'])
        elif 'A Way Out' in title or '逃出生天' in title:
            inferred.update(['动作', '冒险', '合作', '多人', '剧情', '分屏', '越狱'])
        elif 'Moving Out' in title or '胡闹搬家' in title:
            inferred.update(['动作', '冒险', '合作', '多人', '搞笑', '派对游戏', '分屏'])
        elif 'Overcooked' in title or '胡闹厨房' in title or '分手厨房' in title:
            inferred.update(['模拟', '合作', '多人', '搞笑', '派对游戏', '分屏', '时间管理'])
        elif 'Pummel Party' in title or '揍击派对' in title:
            inferred.update(['休闲', '派对游戏', '多人', '对战', '桌游', '搞笑', '迷你游戏'])
        elif 'Gang Beasts' in title or '基佬大乱斗' in title:
            inferred.update(['动作', '派对游戏', '多人', '对战', '搞笑', '物理', '格斗'])
        elif 'Fall Guys' in title or '糖豆人' in title:
            inferred.update(['休闲', '派对游戏', '多人', '竞技', '大逃杀', '平台跳跃', '搞笑'])
        elif 'Stumble Guys' in title:
            inferred.update(['休闲', '派对游戏', '多人', '竞技', '大逃杀', '平台跳跃', '搞笑', '手游'])
        elif 'Human: Fall Flat' in title or '人类一败涂地' in title:
            inferred.update(['动作', '冒险', '解谜', '合作', '多人', '搞笑', '物理', '独立'])
        elif 'Goat Simulator' in title or '山羊模拟器' in title:
            inferred.update(['动作', '冒险', '沙盒', '搞笑', '物理', '独立', '第三人称', '恶搞'])
        elif 'Untitled Goose Game' in title or '无题大鹅模拟' in title:
            inferred.update(['动作', '冒险', '解谜', '搞笑', '独立', '第三人称', '恶作剧', ' stealth'])
        elif 'Among Us' in title or '太空杀' in title:
            inferred.update(['休闲', '派对游戏', '多人', '社交推理', '狼人杀', '2D', '太空'])
        elif 'Town of Salem' in title or '塞勒姆小镇' in title:
            inferred.update(['休闲', '派对游戏', '多人', '社交推理', '狼人杀', '策略', '回合制'])
        elif 'Dungeons & Dragons' in title or 'D&D' in title or '龙与地下城' in title:
            inferred.update(['角色扮演', '桌游', '多人', '社交', '奇幻', '叙事', '纸笔游戏'])
        elif 'Magic: The Gathering' in title or '万智牌' in title or 'MTG' in title:
            inferred.update(['卡牌', '策略', '多人', '竞技', '集换式卡牌', '奇幻'])
        elif 'Pokemon TCG' in title or '宝可梦卡牌' in title:
            inferred.update(['卡牌', '策略', '多人', '竞技', '集换式卡牌', '收集', '养成'])
        elif 'Yu-Gi-Oh' in title or '游戏王' in title:
            inferred.update(['卡牌', '策略', '多人', '竞技', '集换式卡牌', '科幻', '决斗'])
        elif 'Hearthstone' in title or '炉石传说' in title:
            inferred.update(['卡牌', '策略', '多人', '竞技', '集换式卡牌', '奇幻', '魔兽'])
        elif 'Legends of Runeterra' in title or '符文大地传说' in title:
            inferred.update(['卡牌', '策略', '多人', '竞技', '集换式卡牌', '奇幻', '英雄联盟IP'])
        elif 'Gwent' in title or '昆特牌' in title:
            inferred.update(['卡牌', '策略', '多人', '竞技', '集换式卡牌', '奇幻', '巫师IP'])
        elif 'The Elder Scrolls: Legends' in title or '上古卷轴：传奇' in title:
            inferred.update(['卡牌', '策略', '多人', '竞技', '集换式卡牌', '奇幻', '上古卷轴IP'])
        elif 'Shadowverse' in title or '影之诗' in title:
            inferred.update(['卡牌', '策略', '多人', '竞技', '集换式卡牌', '二次元', '动漫'])
        elif 'Clash Royale' in title or '皇室战争' in title:
            inferred.update(['卡牌', '策略', '多人', '竞技', '塔防', 'RTS', '手游', '快节奏'])
        elif 'Clash of Clans' in title or '部落冲突' in title:
            inferred.update(['策略', '模拟', '建造', '经营', '多人', '战争', '手游', '塔防'])
        elif 'Boom Beach' in title or '海岛奇兵' in title:
            inferred.update(['策略', '模拟', '建造', '经营', '多人', '战争', '手游', '塔防'])
        elif 'Brawl Stars' in title or '荒野乱斗' in title:
            inferred.update(['动作', '射击', 'MOBA', '多人', '竞技', '手游', '快节奏', '3v3'])
        elif 'Candy Crush' in title or '糖果传奇' in title:
            inferred.update(['休闲', '消除', '益智', '手游', '免费', '三消'])
        elif 'Angry Birds' in title or '愤怒的小鸟' in title:
            inferred.update(['休闲', '益智', '物理', '手游', '免费', '弹弓', '搞笑'])
        elif 'Subway Surfers' in title or '地铁跑酷' in title:
            inferred.update(['休闲', '跑酷', '无限跑酷', '手游', '免费', '快节奏', '收集'])
        elif 'Temple Run' in title or '神庙逃亡' in title:
            inferred.update(['休闲', '跑酷', '无限跑酷', '手游', '免费', '第三人称', '冒险'])
        elif 'Flappy Bird' in title:
            inferred.update(['休闲', '虐心', '手游', '免费', '像素', '经典'])
        elif '2048' in title:
            inferred.update(['休闲', '益智', '数字', '手游', '免费', '滑动', '经典'])
        elif 'Minesweeper' in title or '扫雷' in title:
            inferred.update(['休闲', '益智', '经典', 'Windows', '免费'])
        elif 'Solitaire' in title or '纸牌' in title:
            inferred.update(['休闲', '益智', '卡牌', '经典', 'Windows', '免费'])
        elif 'Chess' in title or '国际象棋' in title:
            inferred.update(['策略', '桌游', '经典', '双人', '竞技', '回合制'])
        elif 'Go' in title or '围棋' in title:
            inferred.update(['策略', '桌游', '经典', '双人', '竞技', '回合制', '传统'])
        elif 'Mahjong' in title or '麻将' in title:
            inferred.update(['休闲', '桌游', '经典', '多人', '社交', '传统'])
        elif 'Poker' in title or '扑克' in title:
            inferred.update(['休闲', '桌游', '卡牌', '多人', '社交', '赌博', '竞技'])
        elif 'Bridge' in title or '桥牌' in title:
            inferred.update(['策略', '桌游', '卡牌', '多人', '竞技', '合作'])
        elif 'Risk' in title or '风险' in title:
            inferred.update(['策略', '桌游', '战争', '多人', '回合制', '战棋'])
        elif 'Settlers of Catan' in title or '卡坦岛' in title:
            inferred.update(['策略', '桌游', '经营', '多人', '资源管理', '谈判'])
        elif 'Ticket to Ride' in title or '车票之旅' in title:
            inferred.update(['策略', '桌游', '经营', '多人', '铁路', '资源管理'])
        elif 'Carcassonne' in title or '卡卡颂' in title:
            inferred.update(['策略', '桌游', '经营', '多人', '板块放置', '区域控制'])
        elif 'Dominion' in title or '皇舆争霸' in title:
            inferred.update(['策略', '卡牌', '桌游', '多人', '卡牌构筑', '资源管理'])
        elif '7 Wonders' in title or '七大奇迹' in title:
            inferred.update(['策略', '卡牌', '桌游', '多人', '文明', '资源管理', '轮抽'])
        elif 'Small World' in title or '小小世界' in title:
            inferred.update(['策略', '桌游', '多人', '区域控制', '种族', '奇幻'])
        elif 'Pandemic' in title or '瘟疫危机' in title:
            inferred.update(['策略', '桌游', '合作', '多人', '生存', '医疗', '资源管理'])
        elif 'Forbidden Island' in title or '禁闭岛' in title:
            inferred.update(['策略', '桌游', '合作', '多人', '生存', '冒险', '资源管理'])
        elif 'Arkham Horror' in title or '诡镇奇谈' in title:
            inferred.update(['策略', '桌游', '合作', '多人', '恐怖', '克苏鲁', '角色扮演'])
        elif 'Gloomhaven' in title or '幽港迷城' in title:
            inferred.update(['策略', '桌游', '合作', '多人', '角色扮演', '地下城', '战棋'])
        elif 'Mansions of Madness' in title or '疯狂诡宅' in title:
            inferred.update(['策略', '桌游', '合作', '多人', '恐怖', '克苏鲁', '解谜'])
        elif 'Betrayal at House on the Hill' in title or '山屋惊魂' in title:
            inferred.update(['策略', '桌游', '多人', '恐怖', '背叛', '探索', '随机事件'])
        elif 'Dead of Winter' in title or '死亡寒冬' in title:
            inferred.update(['策略', '桌游', '合作', '多人', '生存', '丧尸', '资源管理', '背叛'])
        elif 'This War of Mine' in title or '这是我的战争' in title:
            inferred.update(['生存', '策略', '桌游', '合作', '多人', '战争', '资源管理', '剧情'])
        elif 'Scythe' in title or '镰刀战争' in title:
            inferred.update(['策略', '桌游', '多人', '战棋', '资源管理', '区域控制', '柴油朋克'])
        elif 'Terraforming Mars' in title or '重塑火星' in title:
            inferred.update(['策略', '桌游', '多人', '卡牌', '资源管理', '科幻', '文明建设'])
        elif 'Wingspan' in title or '展翅翱翔' in title:
            inferred.update(['策略', '桌游', '多人', '卡牌', '资源管理', '自然', '鸟类'])
        elif 'Everdell' in title or '仙境幽谷' in title:
            inferred.update(['策略', '桌游', '多人', '卡牌', '资源管理', '奇幻', '工人放置'])
        elif 'Root' in title or '茂林源记' in title:
            inferred.update(['策略', '桌游', '多人', '区域控制', '不对称', '奇幻', '动物'])
        elif 'Dune' in title or '沙丘' in title:
            inferred.update(['策略', '桌游', '多人', '区域控制', '谈判', '背叛', '科幻', '政治'])
        elif 'Twilight Imperium' in title or '曙光帝国' in title:
            inferred.update(['策略', '桌游', '多人', '文明', '科幻', '政治', '史诗'])
        else:
            inferred.add('动作')
            inferred.add('冒险')
    
    return list(inferred)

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
        
        if not game_genres or len(game_genres) == 0:
            inferred = infer_genres_from_game(game)
            if inferred:
                game_genres = inferred
                logger.debug(f"Inferred genres for '{game_title}': {game_genres}")
            else:
                game_genres = ['动作', '冒险']
                logger.debug(f"Default genres for '{game_title}': {game_genres}")
        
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
classic_game_graph = GameGraphBuilder()
