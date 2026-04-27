import os
import logging
import random
from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod
import settings

logger = logging.getLogger(__name__)

class BaseLLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        pass

class MockLLMProvider(BaseLLMProvider):
    def generate(self, prompt: str, **kwargs) -> str:
        logger.warning("Using Mock LLM Provider - no API key configured")
        return self._generate_mock_response(prompt)
    
    def _generate_mock_response(self, prompt: str) -> str:
        is_structured = self._is_structured_prompt(prompt)
        
        if is_structured:
            game_info = self._parse_game_info_from_prompt(prompt)
            return self._generate_structured_mock_response(game_info)
        else:
            game_info = self._parse_game_info_from_prompt(prompt)
            return self._generate_diverse_description(game_info)
    
    def _is_structured_prompt(self, prompt: str) -> bool:
        structured_keywords = [
            '游戏简介', '游戏特色', '剧情概述', '玩法亮点', 
            '适合人群', '推荐理由', '技术表现',
            '输出格式要求', '7个部分'
        ]
        prompt_lower = prompt.lower()
        count = sum(1 for kw in structured_keywords if kw in prompt or kw.lower() in prompt_lower)
        return count >= 3
    
    def _generate_structured_mock_response(self, game_info: Dict[str, Any]) -> str:
        title = game_info['title']
        genres = game_info['genres']
        official_description = game_info['description']
        release_date = game_info['release_date']
        price = game_info['price']
        review = game_info['review']
        score = game_info['score']
        user_preference = game_info['user_preference']
        
        genres_str = ', '.join(genres) if genres else '游戏'
        
        game_title = self._generate_game_title(title, genres_str, official_description)
        
        core_features = self._generate_core_features(title, genres, official_description)
        
        story_overview = self._generate_story_overview(title, genres, official_description)
        
        gameplay_highlights = self._generate_gameplay_highlights(title, genres, official_description)
        
        target_audience = self._generate_target_audience(title, genres, user_preference)
        
        recommendation_reason = self._generate_recommendation_reason(title, genres_str, user_preference, review, score)
        
        technical_performance = self._generate_technical_performance(title, genres)
        
        lines = []
        lines.append("## 🎮 游戏简介")
        lines.append(game_title)
        lines.append("")
        
        lines.append("## ✨ 游戏特色")
        for feature in core_features:
            lines.append(f"- {feature}")
        lines.append("")
        
        lines.append("## 📖 剧情概述")
        lines.append(story_overview)
        lines.append("")
        
        lines.append("## 🎯 玩法亮点")
        for highlight in gameplay_highlights:
            lines.append(f"- {highlight}")
        lines.append("")
        
        lines.append("## 👥 适合人群")
        for audience in target_audience:
            lines.append(f"- {audience}")
        lines.append("")
        
        lines.append("## 💡 推荐理由")
        lines.append(recommendation_reason)
        lines.append("")
        
        lines.append("## 🎨 技术表现")
        for perf in technical_performance:
            lines.append(f"- {perf}")
        
        return '\n'.join(lines)
    
    def _generate_game_title(self, title: str, genres: str, description: str) -> str:
        templates = [
            f"一款充满创新的{genres}游戏，为玩家带来独特的游戏体验",
            f"在{genres}类型中脱颖而出的佳作，重新定义了游戏的魅力",
            f"一款引人入胜的{genres}游戏，每一刻都充满惊喜",
            f"匠心打造的{genres}游戏，品质卓越的游戏体验",
            f"突破传统的{genres}游戏，为玩家带来前所未有的冒险"
        ]
        return random.choice(templates)
    
    def _generate_core_features(self, title: str, genres: List[str], description: str) -> List[str]:
        base_features = []
        
        genre_features = {
            '动作': [
                '流畅的战斗系统，连招机制设计精妙',
                '多样化的武器选择，每种武器都有独特的战斗风格',
                '史诗级的Boss战设计，考验玩家的操作技巧',
                '爽快的打击感，每一次攻击都有真实的反馈'
            ],
            '冒险': [
                '精心设计的谜题和机关，挑战玩家的智慧',
                '广阔的地图探索，每一个角落都可能隐藏着秘密',
                '迷人的角色和NPC互动，塑造了生动的游戏世界',
                '扣人心弦的剧情发展，每一个选择都影响故事走向'
            ],
            '角色扮演': [
                '深度的角色定制系统，打造属于你的独特角色',
                '丰富的技能树和能力升级，自由规划角色发展',
                '庞大的世界观和复杂的人际关系网',
                '多结局设计，每一次游玩都有新的体验'
            ],
            '开放世界': [
                '无缝连接的广袤地图，自由度极高的探索体验',
                '动态的天气和时间系统，增强游戏的沉浸感',
                '丰富的隐藏内容和彩蛋，鼓励玩家主动探索',
                '多样化的任务类型，主线支线交织成丰富的游戏内容'
            ],
            '策略': [
                '深度的战术系统，考验玩家的智慧和判断力',
                '资源管理和基地建设，打造强大的势力',
                '多维度的战略决策，每一步都影响全局',
                '高难度的AI对手，提供持续的挑战'
            ],
            '恐怖': [
                '紧张压抑的氛围营造，让玩家时刻保持警惕',
                '出人意料的惊吓桥段，心理恐怖与Jump Scare结合',
                '压抑的环境设计和音效，增强恐惧感',
                '层层递进的悬疑剧情，逐渐揭开真相'
            ],
            '射击': [
                '精准的射击手感，各种武器都有独特的弹道',
                '多样化的战斗场景，从狭窄走廊到开放战场',
                '丰富的武器库和配件系统，自由定制战斗风格',
                '快节奏的战斗，考验玩家的反应速度'
            ],
            '休闲': [
                '简单易上手的操作，适合各年龄段玩家',
                '轻松愉快的游戏氛围，缓解日常压力',
                '碎片化时间友好，随时可以来一局',
                '丰富的收集和养成元素，提供持续的游戏动力'
            ],
            '模拟': [
                '高度真实的模拟系统，细节处理到位',
                '丰富的经营和管理元素，打造你的理想世界',
                '动态的世界反馈，每一个决策都有可见的影响',
                '高度的自由度，按你想要的方式游玩'
            ]
        }
        
        for genre in genres:
            genre_lower = genre.lower()
            for key, features in genre_features.items():
                if key.lower() in genre_lower or genre_lower in key.lower():
                    base_features.extend(features)
                    break
        
        if not base_features:
            base_features = [
                '精美的画面表现和震撼的音效设计',
                '丰富的游戏内容和引人入胜的剧情',
                '多样化的游戏玩法和创新机制',
                '流畅的操作体验和优秀的游戏优化'
            ]
        
        num_features = random.randint(3, 5)
        return random.sample(base_features, min(num_features, len(base_features)))
    
    def _generate_story_overview(self, title: str, genres: List[str], description: str) -> str:
        if description and len(description) > 50:
            return description[:200] + '...'
        
        genre_stories = {
            '动作': f"在这个危机四伏的世界中，玩家将扮演一名勇敢的战士。面对强大的敌人和险恶的环境，你必须运用智慧和勇气，揭开隐藏在背后的真相。每一场战斗都是生与死的较量，每一个选择都可能改变一切。",
            '冒险': f"一段充满未知的冒险正等待着你。在这个神秘的世界里，隐藏着无数的秘密和宝藏。结识各种有趣的伙伴，解开古老的谜题，探索未知的领域。你的冒险将如何展开，完全取决于你的选择。",
            '角色扮演': f"这是一个关于成长与抉择的故事。在这个广阔的世界中，你将扮演一名初出茅庐的冒险者。通过一次次的挑战和抉择，你将逐渐成长为改变世界的关键人物。你的每一个决定，都在书写属于你自己的传奇。",
            '开放世界': f"欢迎来到这个充满无限可能的世界。在这里，你可以按照自己的节奏和方式去探索和冒险。从繁华的城市到荒凉的荒野，从神秘的遗迹到危险的地下城，每一处都有新的发现等待着你。",
            '策略': f"在这个战乱纷飞的时代，你将扮演一名运筹帷幄的领导者。管理资源、建设势力、制定战略，每一个决策都关系到生死存亡。面对强大的敌人和复杂的局势，你能否带领你的势力走向胜利？",
            '恐怖': f"黑暗中似乎有什么东西在注视着你。在这个充满未知和恐惧的地方，你必须保持警惕。每一个声音都可能是危险的信号，每一个角落都可能隐藏着致命的威胁。你能活着揭开这里的秘密吗？",
            '射击': f"战场上枪声四起，硝烟弥漫。作为一名精英战士，你必须在这个残酷的战场中生存下去。精准的枪法、敏捷的反应、冷静的头脑，这些都是你存活的关键。准备好迎接挑战了吗？",
            '休闲': f"在这个温馨而有趣的世界里，你可以暂时忘却日常的烦恼。无论是建造、种植、收集还是与可爱的角色互动，每一刻都充满着轻松和欢乐。这是一个属于你的悠闲时光。",
            '模拟': f"从今天开始，这个世界将由你来掌控。作为一名管理者/建造者/经营者，你的每一个决策都将影响这个世界的发展。看着你的努力逐渐开花结果，这将是一种无与伦比的成就感。"
        }
        
        for genre in genres:
            genre_lower = genre.lower()
            for key, story in genre_stories.items():
                if key.lower() in genre_lower or genre_lower in key.lower():
                    return story
        
        return f"这是一个关于冒险与成长的故事。在这个独特的游戏世界中，玩家将经历各种挑战和机遇。每一个选择都可能改变你的命运，每一次冒险都可能带来新的发现。准备好开始你的旅程了吗？"
    
    def _generate_gameplay_highlights(self, title: str, genres: List[str], description: str) -> List[str]:
        base_highlights = []
        
        genre_highlights = {
            '动作': [
                '掌握各种战斗技巧，创造属于你的独特连招',
                '在紧张的Boss战中展现你的操作实力',
                '探索不同的武器组合，找到最适合你的战斗风格',
                '在快节奏的战斗中体验肾上腺素飙升的快感'
            ],
            '冒险': [
                '解开一个个精心设计的谜题，获得巨大的成就感',
                '探索地图的每一个角落，发现隐藏的秘密和宝藏',
                '与各种有趣的NPC互动，了解这个世界的故事',
                '根据你的选择，体验不同的剧情分支和结局'
            ],
            '角色扮演': [
                '自由定制你的角色外观、技能和属性',
                '在丰富的技能树中规划你的角色发展路线',
                '通过完成任务和战斗获得经验，不断成长变强',
                '建立和管理与各种角色的关系，影响游戏世界'
            ],
            '开放世界': [
                '在广阔的地图上自由探索，没有任何限制',
                '按照你想要的顺序和方式完成各种任务',
                '发现隐藏的彩蛋和秘密地点，获得独特的奖励',
                '体验动态变化的世界，感受真实的沉浸感'
            ],
            '策略': [
                '制定长远的战略计划，考虑每一个决策的后果',
                '管理有限的资源，做出最优的分配决策',
                '在战场上运用战术，以弱胜强',
                '观察并预测敌人的行动，提前做好准备'
            ],
            '恐怖': [
                '在压抑的氛围中保持冷静，寻找逃生的方法',
                '收集线索，逐渐揭开隐藏在黑暗中的真相',
                '面对各种心理和生理上的恐惧考验',
                '在资源有限的情况下做出艰难的抉择'
            ],
            '射击': [
                '练习精准的枪法，在各种距离下命中目标',
                '熟悉各种武器的特性，灵活切换应对不同敌人',
                '利用地形和掩体，制定战术优势',
                '在快节奏的战斗中保持冷静，做出快速反应'
            ],
            '休闲': [
                '按照自己的节奏游玩，没有任何压力',
                '收集各种可爱或稀有的物品，满足收集欲望',
                '与游戏中的角色建立友谊，体验温馨的互动',
                '在轻松愉快的氛围中放松身心'
            ],
            '模拟': [
                '从无到有建设和发展你的事业/王国/城市',
                '管理各种资源和人员，做出明智的商业决策',
                '看着你的努力逐渐取得成果，获得成就感',
                '应对各种突发事件和挑战，展现你的应变能力'
            ]
        }
        
        for genre in genres:
            genre_lower = genre.lower()
            for key, highlights in genre_highlights.items():
                if key.lower() in genre_lower or genre_lower in key.lower():
                    base_highlights.extend(highlights)
                    break
        
        if not base_highlights:
            base_highlights = [
                '探索广阔的游戏世界，发现隐藏的秘密和宝藏',
                '与各种敌人进行紧张刺激的战斗',
                '完成丰富多样的主线和支线任务',
                '收集资源，升级角色能力和装备'
            ]
        
        num_highlights = random.randint(3, 5)
        return random.sample(base_highlights, min(num_highlights, len(base_highlights)))
    
    def _generate_target_audience(self, title: str, genres: List[str], user_preference: str) -> List[str]:
        audiences = []
        
        genres_str = ', '.join(genres)
        
        audiences.append(f'喜欢{genres_str}类型游戏的玩家 - 这款游戏提供了丰富的{genres_str}元素')
        
        if '动作' in genres_str or '射击' in genres_str:
            audiences.append('追求操作挑战和快节奏战斗的玩家 - 游戏提供了紧张刺激的战斗体验')
        
        if '冒险' in genres_str or '角色扮演' in genres_str:
            audiences.append('热爱精彩故事和角色塑造的玩家 - 游戏有着引人入胜的剧情和角色')
        
        if '开放世界' in genres_str:
            audiences.append('享受自由探索和发现乐趣的玩家 - 广阔的地图上处处是惊喜')
        
        if '策略' in genres_str:
            audiences.append('喜欢思考和规划的玩家 - 游戏考验你的智慧和判断力')
        
        if '恐怖' in genres_str:
            audiences.append('追求刺激和心理挑战的玩家 - 准备好面对你的恐惧')
        
        if '休闲' in genres_str or '模拟' in genres_str:
            audiences.append('想要轻松娱乐、放松身心的玩家 - 游戏提供了悠闲愉快的体验')
        
        if user_preference:
            audiences.append(f'对「{user_preference}」感兴趣的玩家 - 这款游戏特别符合你的兴趣点')
        
        audiences.append('寻找高品质游戏作品的玩家 - 这款游戏在各方面都达到了较高水平')
        
        num_audience = random.randint(3, 5)
        return audiences[:num_audience]
    
    def _generate_recommendation_reason(self, title: str, genres: str, user_preference: str, review: str, score: str) -> str:
        templates = [
            f"这款{genres}游戏在同类型作品中表现出色，无论是画面表现、游戏玩法还是剧情故事都达到了较高水平。",
            f"如果你正在寻找一款高品质的{genres}游戏，这款绝对值得一试。它在各个方面都展现了优秀的制作水准。",
            f"对于喜欢{genres}类型的玩家来说，这款游戏是不可错过的佳作。它不仅继承了该类型的经典元素，还加入了许多创新。"
        ]
        
        base = random.choice(templates)
        
        if user_preference:
            base += f" 如果你对「{user_preference}」感兴趣，这款游戏更是完美契合你的需求。"
        
        if review:
            base += f" 该游戏获得了「{review}」的评价，品质有保障。"
        
        if score:
            base += f" 评分高达{score}，足以证明其优秀品质。"
        
        return base
    
    def _generate_technical_performance(self, title: str, genres: List[str]) -> List[str]:
        performances = [
            '精美的画面表现和光影效果，视觉体验出色',
            '震撼的音效设计和背景音乐，增强游戏沉浸感',
            '流畅的游戏体验和优秀的优化，运行稳定',
            '良好的操作手感和即时反馈，操作体验舒适'
        ]
        
        if '动作' in [g.lower() for g in genres] or '射击' in [g.lower() for g in genres]:
            performances.extend([
                '稳定的帧率表现，确保激烈战斗时的流畅性',
                '精确的碰撞检测和物理引擎，提升战斗真实感'
            ])
        
        if '开放世界' in [g.lower() for g in genres]:
            performances.extend([
                '无缝的地图加载，减少等待时间',
                '动态天气和昼夜系统，视觉效果丰富'
            ])
        
        num_perf = random.randint(3, 4)
        return random.sample(performances, min(num_perf, len(performances)))
    
    def _parse_game_info_from_prompt(self, prompt: str) -> Dict[str, Any]:
        game_info = {
            'title': '未知游戏',
            'genres': [],
            'description': '',
            'release_date': '未知',
            'price': 'N/A',
            'source': 'Unknown',
            'review': '',
            'score': '',
            'user_preference': ''
        }
        
        lines = prompt.split('\n')
        for line in lines:
            line_lower = line.lower()
            
            if '游戏名称' in line or 'title' in line_lower:
                if ':' in line:
                    colon_idx = line.find(':')
                    game_info['title'] = line[colon_idx+1:].strip()
            
            elif '游戏类型' in line or 'genres' in line_lower:
                if ':' in line:
                    colon_idx = line.find(':')
                    genres_str = line[colon_idx+1:].strip()
                    game_info['genres'] = [g.strip() for g in genres_str.split(',')]
            
            elif '发布日期' in line or 'release_date' in line_lower:
                if ':' in line:
                    colon_idx = line.find(':')
                    game_info['release_date'] = line[colon_idx+1:].strip()
            
            elif '价格' in line and '价格历史' not in line_lower:
                if ':' in line:
                    colon_idx = line.find(':')
                    game_info['price'] = line[colon_idx+1:].strip()
            
            elif '来源' in line or 'source' in line_lower:
                if ':' in line:
                    colon_idx = line.find(':')
                    game_info['source'] = line[colon_idx+1:].strip()
            
            elif '玩家评价' in line or 'review' in line_lower:
                if ':' in line:
                    colon_idx = line.find(':')
                    game_info['review'] = line[colon_idx+1:].strip()
            
            elif '评分' in line and '评论' not in line_lower:
                if ':' in line:
                    colon_idx = line.find(':')
                    game_info['score'] = line[colon_idx+1:].strip()
            
            elif '官方简介' in line or 'description' in line_lower:
                if ':' in line:
                    colon_idx = line.find(':')
                    game_info['description'] = line[colon_idx+1:].strip()
            
            elif '用户偏好' in line or 'user_preference' in line_lower:
                if ':' in line:
                    colon_idx = line.find(':')
                    game_info['user_preference'] = line[colon_idx+1:].strip()
        
        return game_info
    
    def _generate_diverse_description(self, game_info: Dict[str, Any]) -> str:
        title = game_info['title']
        genres = game_info['genres']
        official_description = game_info['description']
        release_date = game_info['release_date']
        price = game_info['price']
        review = game_info['review']
        score = game_info['score']
        user_preference = game_info['user_preference']
        
        selected_template = self._select_template_by_genres(genres)
        
        random_variations = self._get_random_variations()
        
        description = selected_template.format(title=title)
        
        description = self._inject_game_details(
            description, 
            title, genres, official_description, release_date, price, review, score, user_preference
        )
        
        description = self._apply_random_variations(description, random_variations)
        
        return description
    
    def _select_template_by_genres(self, genres: List[str]) -> str:
        template_keys = list(settings.MOCK_DESCRIPTIONS.keys())
        template_keys.remove('default')
        
        for genre in genres:
            genre_lower = genre.lower()
            for key in template_keys:
                if key.lower() in genre_lower or genre_lower in key.lower():
                    return settings.MOCK_DESCRIPTIONS[key]
        
        if genres:
            first_genre = genres[0].lower()
            for key in template_keys:
                if key.lower() in first_genre or first_genre in key.lower():
                    return settings.MOCK_DESCRIPTIONS[key]
        
        return settings.MOCK_DESCRIPTIONS['default']
    
    def _get_random_variations(self) -> Dict[str, Any]:
        variations = {
            'emphasis_words': random.sample([
                '绝对', '真正', '十分', '特别', '非常', '极其', '格外', '相当'
            ], 2),
            'recommendation_tones': random.choice([
                '强烈推荐', '不容错过', '值得一试', '必玩之作', '诚意推荐'
            ]),
            'feature_highlights': random.sample([
                '画面表现', '音效设计', '游戏玩法', '剧情故事', '角色塑造',
                '关卡设计', '多人模式', '开放世界', '战斗系统', '解谜元素'
            ], 3),
            'sentiment_adj': random.choice([
                '令人难忘', '震撼人心', '精彩绝伦', '回味无穷', '沉浸其中'
            ])
        }
        return variations
    
    def _inject_game_details(
        self, 
        description: str, 
        title: str, 
        genres: List[str],
        original_desc: str,
        release_date: str,
        price: str,
        review: str,
        score: str,
        user_preference: str
    ) -> str:
        lines = description.split('\n')
        result_lines = []
        
        for line in lines:
            if '游戏特色' in line or '战斗特色' in line or '世界特色' in line or '冒险特色' in line:
                result_lines.append(line)
                if genres:
                    genre_str = '、'.join(genres)
                    result_lines.append(f"- **游戏类型**：{genre_str}")
                if release_date and release_date != '未知':
                    result_lines.append(f"- **发行日期**：{release_date}")
                if price and price != 'N/A':
                    result_lines.append(f"- **价格**：{price}")
            elif '推荐人群' in line:
                result_lines.append(line)
                if user_preference:
                    result_lines.append(f"\n根据您的偏好「{user_preference}」，这款游戏特别符合您的兴趣点。")
            else:
                result_lines.append(line)
        
        return '\n'.join(result_lines)
    
    def _apply_random_variations(self, description: str, variations: Dict[str, Any]) -> str:
        lines = description.split('\n')
        result_lines = []
        
        for line in lines:
            if '备受期待' in line or '热血沸腾' in line or '史诗般' in line or '充满无限可能' in line or '激动人心' in line:
                emphasis = variations['emphasis_words'][0]
                line = line.replace('备受期待', f'{emphasis}备受期待')
                line = line.replace('热血沸腾', f'{emphasis}热血沸腾')
                line = line.replace('史诗般', f'{emphasis}史诗般')
                line = line.replace('充满无限可能', f'{emphasis}充满无限可能')
                line = line.replace('激动人心', f'{emphasis}激动人心')
            
            if '推荐理由' in line:
                result_lines.append(line)
                highlights = '、'.join(variations['feature_highlights'])
                result_lines.append(f"这款游戏在{highlights}等方面都表现出色。")
                result_lines.append(f"整体体验{variations['sentiment_adj']}，{variations['recommendation_tones']}！")
            else:
                result_lines.append(line)
        
        return '\n'.join(result_lines)

SYSTEM_PROMPT_VARIANTS = [
    "你是一位专业的游戏评测员和推荐专家。请用清晰、有吸引力的语言介绍游戏，突出游戏的特色和卖点。",
    "你是一位热情的游戏玩家和推荐者。请用生动有趣的语言分享你对这款游戏的看法，让读者感受到游戏的魅力。",
    "你是一位资深游戏媒体编辑。请撰写一篇简洁但信息量丰富的游戏推荐文章，平衡客观描述和主观感受。",
    "你是一位游戏行业分析师。请从游戏设计、玩法机制、市场定位等角度来介绍这款游戏的独特之处。",
    "你是一位游戏社区的活跃用户。请用口语化、接地气的语言向朋友们推荐这款游戏，分享真实的游玩感受。"
]

DESCRIPTION_ANGLES = [
    "侧重于游戏的玩法特色和操作体验",
    "侧重于游戏的故事剧情和角色塑造",
    "侧重于游戏的画面表现和音效设计",
    "侧重于游戏的创新点和独特之处",
    "侧重于游戏的性价比和适合人群",
    "侧重于游戏的多人模式和社交体验"
]

STRUCTURED_SECTIONS = {
    'game_title': {
        'name': '游戏标题',
        'prompt_template': '请用一句话概括这款游戏的核心定位，类似于副标题的形式。游戏名称：{title}，游戏类型：{genres}。',
        'max_tokens': 50,
        'fallback': '一款{genres}类型的精彩游戏'
    },
    'core_features': {
        'name': '游戏特色',
        'prompt_template': '''请分析以下游戏的核心特色和卖点，用3-5个要点列出。

游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
玩家评价：{review}
发布日期：{release_date}

请以Markdown列表形式输出，每个要点突出一个独特的特色或创新点，使用简洁有力的语言。''',
        'max_tokens': 300,
        'fallback': [
            '精美的画面表现和震撼的音效设计',
            '丰富的游戏内容和引人入胜的剧情',
            '多样化的游戏玩法和创新机制',
            '流畅的操作体验和优秀的游戏优化'
        ]
    },
    'story_overview': {
        'name': '剧情概述',
        'prompt_template': '''请根据以下信息，为这款游戏撰写一段引人入胜的剧情概述。

游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
发布日期：{release_date}

请用生动的语言描述游戏的故事背景、主要角色和核心剧情，保持100-200字左右，激发玩家的好奇心。不要剧透关键剧情。''',
        'max_tokens': 250,
        'fallback': '在这个充满奇幻色彩的游戏世界中，玩家将踏上一段激动人心的冒险旅程。面对各种挑战和机遇，你的每一个选择都将影响故事的走向和最终结局。'
    },
    'gameplay_highlights': {
        'name': '玩法亮点',
        'prompt_template': '''请分析这款游戏的核心玩法机制，列出3-5个主要的玩法亮点。

游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
玩家评价：{review}

请以Markdown列表形式输出，每个要点描述一个独特的玩法机制或游戏体验，让玩家明白"我在游戏里具体会做什么"。''',
        'max_tokens': 300,
        'fallback': [
            '探索广阔的游戏世界，发现隐藏的秘密和宝藏',
            '与各种敌人进行紧张刺激的战斗',
            '完成丰富多样的主线和支线任务',
            '收集资源，升级角色能力和装备'
        ]
    },
    'target_audience': {
        'name': '适合人群',
        'prompt_template': '''请分析这款游戏最适合什么样的玩家群体。

游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
价格：{price}
玩家评价：{review}

请列出3-5类最适合的玩家类型，并简要说明原因。例如："喜欢开放世界探索的玩家 - 游戏提供了广阔的地图和丰富的隐藏内容"。''',
        'max_tokens': 200,
        'fallback': [
            '喜欢{genres}类型游戏的玩家',
            '追求精彩故事和角色塑造的玩家',
            '享受沉浸式游戏体验的玩家',
            '寻找高品质游戏作品的玩家'
        ]
    },
    'recommendation_reason': {
        'name': '推荐理由',
        'prompt_template': '''请为以下游戏撰写一段100-150字的推荐理由，突出为什么玩家应该尝试这款游戏。

游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
发布日期：{release_date}
价格：{price}
评分：{score}
玩家评价：{review}

请结合用户偏好「{user_preference}」（如果有的话），给出有说服力的推荐理由。''',
        'max_tokens': 200,
        'fallback': '这款游戏在同类型作品中表现出色，无论是画面表现、游戏玩法还是剧情故事都达到了较高水平。如果你正在寻找一款高品质的{genres}游戏，这款绝对值得一试。'
    },
    'technical_performance': {
        'name': '技术表现',
        'prompt_template': '''请从技术角度评价这款游戏的表现，包括画面、音效、优化等方面。

游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
玩家评价：{review}

请列出3-4个技术方面的特点或亮点。''',
        'max_tokens': 150,
        'fallback': [
            '精美的画面表现和光影效果',
            '震撼的音效设计和背景音乐',
            '流畅的游戏体验和优秀的优化',
            '良好的操作手感和反馈'
        ]
    }
}

STRUCTURED_OUTPUT_TEMPLATE = '''# {title}

## 🎮 游戏简介
{game_title}

## ✨ 游戏特色
{core_features}

## 📖 剧情概述
{story_overview}

## 🎯 玩法亮点
{gameplay_highlights}

## 👥 适合人群
{target_audience}

## 💡 推荐理由
{recommendation_reason}

## 🎨 技术表现
{technical_performance}'''

class OpenAIProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.model = model
        self._client = None
    
    def _get_client(self):
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("OpenAI package not installed. Run: pip install openai")
        return self._client
    
    def _get_diverse_parameters(self) -> Dict[str, Any]:
        temperature = random.uniform(0.6, 0.9)
        system_prompt = random.choice(SYSTEM_PROMPT_VARIANTS)
        description_angle = random.choice(DESCRIPTION_ANGLES)
        
        return {
            'temperature': temperature,
            'system_prompt': system_prompt,
            'description_angle': description_angle
        }
    
    def generate(self, prompt: str, **kwargs) -> str:
        if not self.api_key:
            raise ValueError("OpenAI API key not configured")
        
        client = self._get_client()
        
        diverse_params = self._get_diverse_parameters()
        
        enhanced_prompt = prompt
        if '请结合用户的偏好' not in prompt:
            enhanced_prompt = f"{prompt}\n\n写作建议：{diverse_params['description_angle']}。"
        
        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": diverse_params['system_prompt']},
                    {"role": "user", "content": enhanced_prompt}
                ],
                max_tokens=kwargs.get("max_tokens", 1000),
                temperature=diverse_params['temperature']
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise

class GameDescriptionGenerator:
    def __init__(self, provider: str = "mock"):
        self.provider = self._create_provider(provider)
    
    def _create_provider(self, provider_name: str) -> BaseLLMProvider:
        if provider_name == "openai":
            return OpenAIProvider()
        elif provider_name == "mock":
            return MockLLMProvider()
        else:
            logger.warning(f"Unknown provider: {provider_name}, using mock")
            return MockLLMProvider()
    
    def generate_description(self, game: Dict[str, Any], user_preference: str = "") -> str:
        title = game.get('title', '未知游戏')
        genres = ', '.join(game.get('genres', [])) or '未分类'
        description = game.get('description', '')
        release_date = game.get('release_date', '未知')
        price = game.get('price', 'N/A')
        source = game.get('source', 'Unknown')
        review = game.get('review', '')
        score = game.get('score', '')
        
        prompt = self._build_prompt(
            title=title,
            genres=genres,
            description=description,
            release_date=release_date,
            price=price,
            source=source,
            review=review,
            score=score,
            user_preference=user_preference
        )
        
        try:
            return self.provider.generate(prompt)
        except Exception as e:
            logger.error(f"Failed to generate description: {e}")
            return self._generate_fallback_description(
                title, genres, description, release_date, price, review, score
            )
    
    def generate_structured_description(self, game: Dict[str, Any], user_preference: str = "") -> Dict[str, Any]:
        title = game.get('title', '未知游戏')
        genres = ', '.join(game.get('genres', [])) or '未分类'
        description = game.get('description', '')
        release_date = game.get('release_date', '未知')
        price = game.get('price', 'N/A')
        source = game.get('source', 'Unknown')
        review = game.get('review', '')
        score = game.get('score', '')
        
        logger.info(f"Generating structured description for: {title}")
        
        prompt = self._build_structured_prompt(
            title=title,
            genres=genres,
            description=description,
            release_date=release_date,
            price=price,
            source=source,
            review=review,
            score=score,
            user_preference=user_preference
        )
        
        try:
            response = self.provider.generate(prompt)
            structured_data = self._parse_structured_response(response, title, genres, user_preference)
            return structured_data
        except Exception as e:
            logger.error(f"Failed to generate structured description: {e}")
            return self._generate_fallback_structured_description(
                title, genres, description, release_date, price, review, score, user_preference
            )
    
    def _build_structured_prompt(
        self,
        title: str,
        genres: str,
        description: str,
        release_date: str,
        price: str,
        source: str,
        review: str,
        score: str,
        user_preference: str
    ) -> str:
        prompt_parts = [
            "请为以下游戏生成一份详细的、个性化的游戏推荐内容。请严格按照以下格式和要求输出：\n",
            f"\n【游戏基本信息】",
            f"- 游戏名称：{title}",
            f"- 游戏类型：{genres}",
            f"- 发布日期：{release_date}",
        ]
        
        if price != 'N/A':
            prompt_parts.append(f"- 价格：{price}")
        
        if source:
            prompt_parts.append(f"- 来源：{source}")
        
        if review:
            prompt_parts.append(f"- 玩家评价：{review}")
        
        if score:
            prompt_parts.append(f"- 评分：{score}")
        
        if description:
            prompt_parts.append(f"\n【官方简介】{description}")
        
        if user_preference:
            prompt_parts.append(f"\n【用户偏好】{user_preference}")
            prompt_parts.append("\n请结合用户的偏好，突出这款游戏可能吸引用户的特点。")
        
        prompt_parts.append("""\n\n【输出格式要求】
请严格按照以下7个部分输出内容，每个部分使用指定的标题：

1. 🎮 游戏简介
   用一句话概括这款游戏的核心定位，类似于副标题的形式。

2. ✨ 游戏特色
   列出3-5个核心特色和卖点，每个特色用简短的Markdown列表项（- 开头）。
   每个特色应该突出游戏的独特之处或创新点。

3. 📖 剧情概述
   用100-200字描述游戏的故事背景和核心剧情。
   不要剧透关键情节，保持神秘感，激发玩家的好奇心。

4. 🎯 玩法亮点
   列出3-5个主要的玩法机制和游戏体验，每个用Markdown列表项。
   让玩家明白"我在游戏里具体会做什么"。

5. 👥 适合人群
   列出3-5类最适合的玩家类型，每个类型简要说明原因。
   格式示例：喜欢开放世界探索的玩家 - 游戏提供了广阔的地图和丰富的隐藏内容

6. 💡 推荐理由
   用100-150字给出有说服力的推荐理由。
   如果有用户偏好，请结合偏好进行推荐。

7. 🎨 技术表现
   列出3-4个技术方面的特点，包括画面、音效、优化等。
   每个特点用Markdown列表项。

【重要要求】
- 所有内容必须使用中文撰写
- 每个部分的内容要个性化，根据游戏的实际信息进行创作
- 不要使用模板化的、千篇一律的语言
- 保持语言生动有趣，同时保持专业性
- 字数控制：每个部分不要过长，保持简洁有力
- 不要在输出中包含【】这样的标记符号""")
        
        return '\n'.join(prompt_parts)
    
    def _parse_structured_response(self, response: str, title: str, genres: str, user_preference: str) -> Dict[str, Any]:
        sections = {
            'title': title,
            'genres': genres,
            'game_title': '',
            'core_features': [],
            'story_overview': '',
            'gameplay_highlights': [],
            'target_audience': [],
            'recommendation_reason': '',
            'technical_performance': [],
            'raw_response': response
        }
        
        lines = response.split('\n')
        current_section = None
        
        section_mapping = {
            '游戏简介': 'game_title',
            '游戏特色': 'core_features',
            '剧情概述': 'story_overview',
            '玩法亮点': 'gameplay_highlights',
            '适合人群': 'target_audience',
            '推荐理由': 'recommendation_reason',
            '技术表现': 'technical_performance'
        }
        
        current_list_section = None
        
        for line in lines:
            line = line.strip()
            
            if not line:
                continue
            
            for section_name, section_key in section_mapping.items():
                if section_name in line:
                    current_section = section_key
                    current_list_section = None
                    break
            
            if current_section:
                if line.startswith('- ') or line.startswith('• '):
                    list_item = line.lstrip('- ').lstrip('• ').strip()
                    
                    if current_section in ['core_features', 'gameplay_highlights', 'target_audience', 'technical_performance']:
                        if list_item:
                            sections[current_section].append(list_item)
                elif ' - ' in line and current_section in ['target_audience']:
                    if line and not any(sm in line for sm in section_mapping.keys()):
                        sections[current_section].append(line)
                else:
                    if current_section in ['game_title', 'story_overview', 'recommendation_reason']:
                        if not any(sm in line for sm in section_mapping.keys()):
                            if sections[current_section]:
                                sections[current_section] += ' ' + line
                            else:
                                sections[current_section] = line
        
        for key in ['game_title', 'story_overview', 'recommendation_reason']:
            if not sections[key]:
                fallback = STRUCTURED_SECTIONS.get(key, {}).get('fallback', '')
                if isinstance(fallback, str):
                    sections[key] = fallback.format(genres=genres, title=title)
                else:
                    sections[key] = f"这是一款{genres}类型的游戏。"
        
        for key in ['core_features', 'gameplay_highlights', 'target_audience', 'technical_performance']:
            if not sections[key]:
                fallback = STRUCTURED_SECTIONS.get(key, {}).get('fallback', [])
                if isinstance(fallback, list):
                    sections[key] = [item.format(genres=genres) for item in fallback]
        
        return sections
    
    def _generate_fallback_structured_description(
        self,
        title: str,
        genres: str,
        description: str,
        release_date: str,
        price: str,
        review: str,
        score: str,
        user_preference: str
    ) -> Dict[str, Any]:
        return {
            'title': title,
            'genres': genres,
            'game_title': f"一款{genres}类型的精彩游戏",
            'core_features': [
                '精美的画面表现和震撼的音效设计',
                '丰富的游戏内容和引人入胜的剧情',
                '多样化的游戏玩法和创新机制',
                '流畅的操作体验和优秀的游戏优化'
            ],
            'story_overview': description or f"在这个充满奇幻色彩的游戏世界中，玩家将踏上一段激动人心的冒险旅程。面对各种挑战和机遇，你的每一个选择都将影响故事的走向和最终结局。",
            'gameplay_highlights': [
                '探索广阔的游戏世界，发现隐藏的秘密和宝藏',
                '与各种敌人进行紧张刺激的战斗',
                '完成丰富多样的主线和支线任务',
                '收集资源，升级角色能力和装备'
            ],
            'target_audience': [
                f'喜欢{genres}类型游戏的玩家 - 这款游戏提供了丰富的{genres}元素',
                '追求精彩故事和角色塑造的玩家 - 游戏有着引人入胜的剧情',
                '享受沉浸式游戏体验的玩家 - 精美的画面和音效营造了出色的沉浸感',
                '寻找高品质游戏作品的玩家 - 这款游戏在各方面都达到了较高水平'
            ],
            'recommendation_reason': f"这款{genres}游戏在同类型作品中表现出色，无论是画面表现、游戏玩法还是剧情故事都达到了较高水平。{'如果你对' + user_preference + '感兴趣，这款游戏绝对值得一试。' if user_preference else '如果你正在寻找一款高品质的' + genres + '游戏，这款绝对值得尝试。'}",
            'technical_performance': [
                '精美的画面表现和光影效果',
                '震撼的音效设计和背景音乐',
                '流畅的游戏体验和优秀的优化',
                '良好的操作手感和反馈'
            ],
            'raw_response': None
        }
    
    def structured_to_markdown(self, structured_data: Dict[str, Any]) -> str:
        lines = [f"# {structured_data.get('title', '未知游戏')}"]
        
        if structured_data.get('game_title'):
            lines.append(f"\n## 🎮 游戏简介")
            lines.append(structured_data['game_title'])
        
        if structured_data.get('core_features'):
            lines.append(f"\n## ✨ 游戏特色")
            for feature in structured_data['core_features']:
                lines.append(f"- {feature}")
        
        if structured_data.get('story_overview'):
            lines.append(f"\n## 📖 剧情概述")
            lines.append(structured_data['story_overview'])
        
        if structured_data.get('gameplay_highlights'):
            lines.append(f"\n## 🎯 玩法亮点")
            for highlight in structured_data['gameplay_highlights']:
                lines.append(f"- {highlight}")
        
        if structured_data.get('target_audience'):
            lines.append(f"\n## 👥 适合人群")
            for audience in structured_data['target_audience']:
                lines.append(f"- {audience}")
        
        if structured_data.get('recommendation_reason'):
            lines.append(f"\n## 💡 推荐理由")
            lines.append(structured_data['recommendation_reason'])
        
        if structured_data.get('technical_performance'):
            lines.append(f"\n## 🎨 技术表现")
            for perf in structured_data['technical_performance']:
                lines.append(f"- {perf}")
        
        return '\n'.join(lines)
    
    def _build_prompt(
        self,
        title: str,
        genres: str,
        description: str,
        release_date: str,
        price: str,
        source: str,
        review: str,
        score: str,
        user_preference: str
    ) -> str:
        prompt_parts = [
            f"请为以下游戏生成一段吸引人的推荐介绍：\n",
            f"\n游戏名称：{title}",
            f"游戏类型：{genres}",
            f"发布日期：{release_date}",
        ]
        
        if price != 'N/A':
            prompt_parts.append(f"价格：{price}")
        
        if source:
            prompt_parts.append(f"来源：{source}")
        
        if review:
            prompt_parts.append(f"玩家评价：{review}")
        
        if score:
            prompt_parts.append(f"评分：{score}")
        
        if description:
            prompt_parts.append(f"\n官方简介：{description}")
        
        if user_preference:
            prompt_parts.append(f"\n\n用户偏好：{user_preference}")
            prompt_parts.append("\n请结合用户的偏好，突出这款游戏可能吸引用户的特点。")
        
        prompt_parts.append("""\n\n请用中文撰写，要求：
1. 标题明确，吸引眼球
2. 段落清晰，结构分明
3. 突出游戏的特色和卖点
4. 给出推荐的理由
5. 字数控制在200-500字之间
6. 使用Markdown格式，适当使用加粗和列表""")
        
        return '\n'.join(prompt_parts)
    
    def _generate_fallback_description(
        self,
        title: str,
        genres: str,
        description: str,
        release_date: str,
        price: str,
        review: str,
        score: str
    ) -> str:
        parts = [f"## {title}\n"]
        
        if description:
            parts.append(f"{description}\n")
        else:
            parts.append(f"这是一款{genres}类型的游戏。\n")
        
        parts.append("\n### 游戏信息：")
        info_items = []
        if genres:
            info_items.append(f"- **游戏类型**：{genres}")
        if release_date:
            info_items.append(f"- **发布日期**：{release_date}")
        if price != 'N/A':
            info_items.append(f"- **价格**：{price}")
        if review:
            info_items.append(f"- **玩家评价**：{review}")
        if score:
            info_items.append(f"- **评分**：{score}")
        
        parts.extend(info_items)
        parts.append("\n### 推荐理由：")
        parts.append("这款游戏在同类型游戏中表现出色，值得玩家尝试。")
        
        return '\n'.join(parts)
    
    def generate_graph_summary(self, graph_data: dict, is_classic: bool = False) -> str:
        stats = graph_data.get('stats', {})
        nodes = graph_data.get('nodes', [])
        
        game_count = stats.get('game_count', 0)
        genre_count = stats.get('genre_count', 0)
        total_edges = stats.get('total_edges', 0)
        genre_game_counts = stats.get('genre_game_counts', {})
        
        game_nodes = [n for n in nodes if n.get('type') == 'game']
        genre_nodes = [n for n in nodes if n.get('type') == 'genre']
        
        sorted_genres = sorted(genre_game_counts.items(), key=lambda x: x[1], reverse=True)
        top_genres = sorted_genres[:5]
        
        graph_type = "经典游戏" if is_classic else "近期游戏"
        
        prompt = self._build_graph_summary_prompt(
            graph_type=graph_type,
            game_count=game_count,
            genre_count=genre_count,
            top_genres=top_genres,
            game_nodes=game_nodes,
            is_classic=is_classic
        )
        
        try:
            return self.provider.generate(prompt)
        except Exception as e:
            logger.error(f"Failed to generate graph summary: {e}")
            return self._generate_fallback_graph_summary(
                graph_type=graph_type,
                game_count=game_count,
                genre_count=genre_count,
                top_genres=top_genres
            )
    
    def _build_graph_summary_prompt(
        self,
        graph_type: str,
        game_count: int,
        genre_count: int,
        top_genres: list,
        game_nodes: list,
        is_classic: bool = False
    ) -> str:
        prompt_parts = [
            f"请为以下{graph_type}关系云图生成一段简明扼要的总结分析：\n",
            f"\n【云图基本信息】",
            f"- 游戏总数: {game_count} 个",
            f"- 游戏类型数: {genre_count} 种",
        ]
        
        if top_genres:
            prompt_parts.append(f"\n【热门类型排行】")
            for i, (genre, count) in enumerate(top_genres, 1):
                prompt_parts.append(f"{i}. {genre}（{count}个游戏）")
        
        if game_nodes and len(game_nodes) > 0:
            prompt_parts.append(f"\n【部分游戏示例】")
            sample_games = game_nodes[:8]
            for game in sample_games:
                title = game.get('title', game.get('label', 'Unknown'))
                genres = ', '.join(game.get('genres', [])) or '未知类型'
                price = game.get('price', 'N/A')
                release_date = game.get('release_date', '未知')
                game_info = f"- {title}"
                if genres and genres != '未知类型':
                    game_info += f"（{genres}）"
                if price != 'N/A':
                    game_info += f" - 价格: {price}"
                if release_date != '未知':
                    game_info += f" - 发行: {release_date}"
                prompt_parts.append(game_info)
        
        if is_classic:
            prompt_parts.append("""\n\n请用中文撰写云图总结，要求：
1. 分析这些经典游戏的类型分布特点
2. 指出哪些类型在经典游戏中最受欢迎
3. 总结经典游戏的共同特征和趋势
4. 字数控制在200-400字之间
5. 使用Markdown格式，适当使用加粗和列表""")
        else:
            prompt_parts.append("""\n\n请用中文撰写云图总结，要求：
1. 分析近期游戏的类型分布特点
2. 指出哪些类型是近期的热门趋势
3. 总结近期游戏市场的动态
4. 字数控制在200-400字之间
5. 使用Markdown格式，适当使用加粗和列表""")
        
        return '\n'.join(prompt_parts)
    
    def _generate_fallback_graph_summary(
        self,
        graph_type: str,
        game_count: int,
        genre_count: int,
        top_genres: list
    ) -> str:
        parts = [f"## {graph_type}云图概览\n"]
        
        parts.append(f"**基本统计**：")
        parts.append(f"- 游戏总数：{game_count} 个")
        parts.append(f"- 类型总数：{genre_count} 种\n")
        
        if top_genres:
            parts.append("**热门类型分布**：")
            for i, (genre, count) in enumerate(top_genres, 1):
                parts.append(f"{i}. **{genre}**：包含 {count} 个游戏")
            parts.append("")
        
        if graph_type == "经典游戏":
            parts.append("**分析总结**：")
            parts.append("这些经典游戏展示了游戏史上最受欢迎的类型和作品。从类型分布来看，动作、冒险、角色扮演等类型在经典游戏中占据主导地位，这些类型的游戏往往具有深厚的故事背景、丰富的游戏机制和持久的玩家吸引力。")
        else:
            parts.append("**分析总结**：")
            parts.append("近期游戏市场呈现多元化发展趋势，各种类型的游戏都有新作推出。热门类型反映了当前玩家的兴趣偏好和市场动态。建议关注近期发行的游戏，以把握最新的游戏趋势。")
        
        return '\n'.join(parts)
