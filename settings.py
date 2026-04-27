"""
游戏搜索推荐系统配置文件
=========================

此文件包含所有可配置的参数。请根据需要修改以下配置。

重要提示：
- 敏感信息（如API密钥）建议使用环境变量覆盖
- 修改配置后需要重启服务才能生效
- API密钥会自动脱敏，不会在日志中完整显示
"""

import os
import secrets
from typing import Optional

# ==========================================
# 基础配置
# ==========================================

DEFAULT_SECRET_KEY = secrets.token_hex(32)
SECRET_KEY = os.environ.get('SECRET_KEY', DEFAULT_SECRET_KEY)

DEBUG = os.environ.get('FLASK_DEBUG', 'true').lower() == 'true'

HOST = os.environ.get('FLASK_HOST', '0.0.0.0')

PORT = int(os.environ.get('FLASK_PORT', 5000))

# ==========================================
# 大模型服务配置
# ==========================================

MODEL_PROVIDER = os.environ.get('MODEL_PROVIDER', os.environ.get('LLM_PROVIDER', 'mock'))
API_KEY = os.environ.get('API_KEY', '')
MODEL_NAME = os.environ.get('MODEL_NAME', '')

OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', API_KEY if MODEL_PROVIDER == 'openai' else '')
OPENAI_MODEL = os.environ.get('OPENAI_MODEL', MODEL_NAME if MODEL_PROVIDER == 'openai' else 'gpt-3.5-turbo')
OPENAI_MAX_TOKENS = int(os.environ.get('OPENAI_MAX_TOKENS', 1500))
OPENAI_TEMPERATURE = float(os.environ.get('OPENAI_TEMPERATURE', 0.7))

DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', API_KEY if MODEL_PROVIDER == 'deepseek' else '')
DEEPSEEK_MODEL = os.environ.get('DEEPSEEK_MODEL', MODEL_NAME if MODEL_PROVIDER == 'deepseek' else 'deepseek-chat')
DEEPSEEK_BASE_URL = os.environ.get('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')

QIANWEN_API_KEY = os.environ.get('DASHSCOPE_API_KEY', API_KEY if MODEL_PROVIDER == 'qianwen' else '')
QIANWEN_MODEL = os.environ.get('QIANWEN_MODEL', MODEL_NAME if MODEL_PROVIDER == 'qianwen' else 'qwen-plus')

MODEL_SERVICE_MAP = {
    'openai': {
        'name': 'OpenAI GPT',
        'models': ['gpt-4o', 'gpt-4-turbo', 'gpt-4', 'gpt-3.5-turbo'],
        'default_model': 'gpt-3.5-turbo',
        'api_key_env': 'OPENAI_API_KEY',
        'base_url_env': 'OPENAI_BASE_URL',
        'default_base_url': None,
        'enabled': bool(OPENAI_API_KEY),
    },
    'deepseek': {
        'name': 'DeepSeek',
        'models': ['deepseek-chat', 'deepseek-coder'],
        'default_model': 'deepseek-chat',
        'api_key_env': 'DEEPSEEK_API_KEY',
        'base_url_env': 'DEEPSEEK_BASE_URL',
        'default_base_url': 'https://api.deepseek.com/v1',
        'enabled': bool(DEEPSEEK_API_KEY),
    },
    'qianwen': {
        'name': '阿里通义千问',
        'models': ['qwen-plus', 'qwen-max', 'qwen-turbo'],
        'default_model': 'qwen-plus',
        'api_key_env': 'DASHSCOPE_API_KEY',
        'base_url_env': None,
        'default_base_url': None,
        'enabled': bool(QIANWEN_API_KEY),
    },
    'mock': {
        'name': '模拟模式(测试用)',
        'models': ['mock'],
        'default_model': 'mock',
        'api_key_env': None,
        'base_url_env': None,
        'default_base_url': None,
        'enabled': True,
    }
}

def get_configured_provider():
    if MODEL_PROVIDER != 'mock':
        return MODEL_PROVIDER
    
    for provider_name, config in MODEL_SERVICE_MAP.items():
        if provider_name == 'mock':
            continue
        if config['enabled']:
            return provider_name
    
    return 'mock'

def get_api_config(provider: str):
    config = MODEL_SERVICE_MAP.get(provider, MODEL_SERVICE_MAP['mock'])
    
    api_key = None
    if config['api_key_env']:
        api_key = os.environ.get(config['api_key_env'], '')
    
    base_url = None
    if config['base_url_env']:
        base_url = os.environ.get(config['base_url_env'])
    if not base_url and config['default_base_url']:
        base_url = config['default_base_url']
    
    model = os.environ.get(f'{provider.upper()}_MODEL', config['default_model'])
    if model not in config['models'] and model != 'mock':
        model = config['default_model']
    
    return {
        'provider': provider,
        'name': config['name'],
        'api_key': api_key,
        'base_url': base_url,
        'model': model,
        'models': config['models'],
        'enabled': config['enabled'] if provider != 'mock' else True,
    }

LLM_CONFIG = get_api_config(get_configured_provider())

MOCK_DESCRIPTIONS = {
    'default': """
## {title}

这是一款备受期待的游戏大作！

### 游戏特色：
- 精美的画面和震撼的音效
- 丰富的游戏内容和剧情
- 多样化的游戏玩法
- 支持多人联机模式

### 玩家评价：
这款游戏凭借其出色的游戏设计和沉浸式的游戏体验，获得了玩家们的广泛好评。

### 推荐理由：
如果你正在寻找一款高质量的游戏，这款绝对值得尝试。
""",
    
    '动作': """
## {title} ⚔️

一款热血沸腾的动作游戏！

### 战斗特色：
- 流畅的战斗系统和连招机制
- 多样化的武器和技能选择
- 史诗级的Boss战
- 爽快的打击感

### 游戏体验：
每一场战斗都充满挑战与策略，让你体验最纯粹的动作游戏乐趣。

### 推荐人群：
适合喜欢快节奏战斗、追求操作技巧的玩家。
""",
    
    '角色扮演': """
## {title} 🧙

一场史诗般的冒险旅程！

### 游戏特色：
- 深度的角色定制系统
- 丰富的支线任务和剧情分支
- 庞大的开放世界探索
- 复杂的人际关系系统

### 故事体验：
你的每一个选择都会影响世界的走向，书写属于你的传奇故事。

### 推荐人群：
适合喜欢沉浸在故事世界、享受角色成长的玩家。
""",
    
    '开放世界': """
## {title} 🌍

一个充满无限可能的世界！

### 世界特色：
- 无缝连接的广袤地图
- 动态的天气和时间系统
- 丰富的隐藏内容和彩蛋
- 自由的探索方式

### 游戏体验：
你可以按照自己的节奏探索这个世界，发现隐藏的秘密和宝藏。

### 推荐人群：
适合喜欢自由探索、享受发现乐趣的玩家。
""",
    
    '冒险': """
## {title} 🗺️

一段激动人心的冒险之旅！

### 冒险特色：
- 精心设计的谜题和机关
- 迷人的角色和NPC互动
- 美丽的场景和环境
- 扣人心弦的剧情发展

### 游戏体验：
每一步都可能发现新的惊喜，让你沉浸在这个奇妙的世界中。

### 推荐人群：
适合喜欢解谜、探索和故事驱动游戏的玩家。
""",
    
    '策略': """
## {title} ♟️

智慧与策略的较量！

### 策略特色：
- 深度的战术系统
- 资源管理和建设
- 多维度的战略决策
- 高难度的AI对手

### 游戏体验：
每一个决策都可能改变战局，考验你的智慧和判断力。

### 推荐人群：
适合喜欢思考、享受策略博弈的玩家。
""",
    
    '恐怖': """
## {title} 👻

一场惊心动魄的恐怖体验！

### 恐怖特色：
- 营造紧张氛围的音效和音乐
- 出人意料的惊吓桥段
- 心理恐怖元素
- 压抑的环境设计

### 游戏体验：
做好准备迎接一场让你心跳加速的恐怖之旅。

### 推荐人群：
适合喜欢挑战恐惧、追求刺激体验的玩家。
""",
    
    '独立': """
## {title} ✨

一款充满创意的独立游戏！

### 游戏特色：
- 独特的美术风格
- 创新的游戏机制
- 开发者的心血结晶
- 可能让你惊喜的小细节

### 游戏体验：
独立游戏往往能带来大厂作品所没有的独特体验。

### 推荐人群：
适合喜欢发掘小众精品、欣赏创意的玩家。
""",
    
    '休闲': """
## {title} 🎮

轻松愉快的休闲时光！

### 游戏特色：
- 简单易上手的操作
- 适合碎片化时间游玩
- 轻松愉快的氛围
- 没有压力的游戏体验

### 游戏体验：
在忙碌的生活中，给自己一段放松的游戏时光。

### 推荐人群：
适合所有想要轻松娱乐、打发时间的玩家。
"""
}

# ==========================================
# 爬虫配置
# ==========================================

CRAWLER_TIMEOUT = int(os.environ.get('CRAWLER_TIMEOUT', 20))

CRAWLER_MAX_RETRIES = int(os.environ.get('CRAWLER_MAX_RETRIES', 3))

CRAWLER_DELAY = float(os.environ.get('CRAWLER_DELAY', 1.0))

STEAM_ENABLED = os.environ.get('STEAM_ENABLED', 'true').lower() == 'true'

IGN_ENABLED = os.environ.get('IGN_ENABLED', 'true').lower() == 'true'

MAX_GAMES_PER_SOURCE = int(os.environ.get('MAX_GAMES_PER_SOURCE', 30))

# ==========================================
# 推荐系统配置
# ==========================================

MAX_RECOMMENDATIONS = int(os.environ.get('MAX_RECOMMENDATIONS', 5))

KEYWORD_MATCH_WEIGHT_TITLE = float(os.environ.get('KEYWORD_WEIGHT_TITLE', 5.0))
KEYWORD_MATCH_WEIGHT_DESCRIPTION = float(os.environ.get('KEYWORD_WEIGHT_DESC', 2.0))
KEYWORD_MATCH_WEIGHT_GENRE = float(os.environ.get('KEYWORD_WEIGHT_GENRE', 4.0))

GENRE_MATCH_WEIGHT = float(os.environ.get('GENRE_WEIGHT', 3.0))

ENABLE_FALLBACK_WHEN_NO_MATCH = True

# ==========================================
# 游戏类型配置
# ==========================================

GAME_GENRES = [
    "动作", "冒险", "角色扮演", "射击", "策略", "模拟",
    "体育", "竞速", "解谜", "休闲", "恐怖", "生存",
    "开放世界", "独立游戏", "多人", "单人", "RPG",
    "FPS", "TPS", "MOBA", "卡牌", "塔防", "格斗"
]

GENRE_KEYWORDS = {
    '动作': ['动作', '动作游戏', 'act', 'action', '打击', '战斗', '连招'],
    '冒险': ['冒险', '探险', 'adventure', 'avg', '探索', '解谜冒险'],
    '角色扮演': ['角色扮演', 'rpg', 'role-playing', '角色', '养成', '剧情'],
    '射击': ['射击', 'fps', 'tps', 'shooter', '枪战', '打枪'],
    '策略': ['策略', '战棋', 'slg', 'strategy', '战术', '计谋'],
    '模拟': ['模拟', '经营', 'sim', 'simulation', '养成', '建造'],
    '体育': ['体育', 'sport', '运动', '足球', '篮球', '竞技'],
    '竞速': ['竞速', '赛车', 'racing', '速度', '驾驶'],
    '解谜': ['解谜', '益智', 'puzzle', '解密', '推理', '悬疑'],
    '休闲': ['休闲', '放置', 'idle', 'casual', '轻松', '解压'],
    '恐怖': ['恐怖', '惊悚', 'horror', '吓人', '生存恐怖'],
    '生存': ['生存', '生存游戏', 'survival', '活下去'],
    '开放世界': ['开放世界', '开放', 'open world', '沙盒', '无缝'],
    '独立游戏': ['独立', '独立游戏', 'indie', '小众', '创意'],
    '多人': ['多人', '联机', 'multiplayer', '合作', '对战'],
    '单人': ['单人', '单机', 'single', '离线']
}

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

# ==========================================
# 帮助函数
# ==========================================

def get(key: str, default: Optional[str] = None) -> Optional[str]:
    return globals().get(key.upper(), default) or os.environ.get(key, default)

def get_int(key: str, default: int = 0) -> int:
    value = get(key)
    if value is None:
        return default
    try:
        return int(value)
    except (ValueError, TypeError):
        return default

def get_float(key: str, default: float = 0.0) -> float:
    value = get(key)
    if value is None:
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def get_bool(key: str, default: bool = False) -> bool:
    value = get(key)
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).lower() in ['true', '1', 'yes', 'on']

def print_config_summary():
    from utils.security import mask_api_key, security_manager
    
    print("\n" + "="*60)
    print("          游戏搜索推荐系统 - 配置摘要")
    print("="*60)
    print(f"\n【服务配置】")
    print(f"  主机地址: {HOST}")
    print(f"  端口: {PORT}")
    print(f"  调试模式: {'开启' if DEBUG else '关闭'}")
    
    print(f"\n【大模型配置】")
    print(f"  当前提供商: {LLM_CONFIG['name']}")
    print(f"  模型: {LLM_CONFIG['model']}")
    if MODEL_PROVIDER != 'mock':
        api_key = LLM_CONFIG.get('api_key', '')
        if api_key:
            masked_key = mask_api_key(api_key)
            print(f"  API Key: {masked_key}")
        else:
            print(f"  API Key: 未配置")
    
    print(f"\n【可用模型服务】")
    for provider_name, config in MODEL_SERVICE_MAP.items():
        status = "[已启用]" if config['enabled'] or provider_name == 'mock' else "[未配置]"
        
        if config['enabled'] and config.get('api_key_env'):
            key = os.environ.get(config['api_key_env'], '')
            if key:
                masked_key = mask_api_key(key)
                status = f"[已配置: {masked_key}]"
        
        print(f"  - {config['name']}: {status}")
    
    print(f"\n【爬虫配置】")
    print(f"  Steam: {'启用' if STEAM_ENABLED else '禁用'}")
    print(f"  IGN: {'启用' if IGN_ENABLED else '禁用'}")
    print(f"  每个源最大游戏数: {MAX_GAMES_PER_SOURCE}")
    
    print(f"\n【推荐配置】")
    print(f"  最大推荐数: {MAX_RECOMMENDATIONS}")
    print(f"  无匹配时返回热门: {'是' if ENABLE_FALLBACK_WHEN_NO_MATCH else '否'}")
    
    print(f"\n【安全提示】")
    print("  - API密钥已自动脱敏，不会完整显示")
    print("  - 请确保 .env 文件已添加到 .gitignore")
    print("  - 生产环境请禁用调试模式")
    
    print(f"\n【提示】")
    print("  要切换模型服务，请设置环境变量 MODEL_PROVIDER")
    print("  例如: set MODEL_PROVIDER=deepseek  (Windows)")
    print("  例如: export MODEL_PROVIDER=qianwen  (Linux/Mac)")
    print("="*60 + "\n")
    
    security_manager.print_security_report()
