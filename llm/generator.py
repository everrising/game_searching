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
        game_info = self._parse_game_info_from_prompt(prompt)
        return self._generate_diverse_description(game_info)
    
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
