import os
import logging
from typing import Dict, Any, Optional
from abc import ABC, abstractmethod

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
        game_title = "未知游戏"
        if "game" in prompt.lower() or "游戏" in prompt:
            if "title" in prompt.lower():
                start = prompt.lower().find("title") + len("title")
                if ":" in prompt[start:start+50]:
                    colon_idx = prompt.find(":", start)
                    next_newline = prompt.find("\n", colon_idx)
                    if next_newline > colon_idx:
                        game_title = prompt[colon_idx+1:next_newline].strip()
        
        return f"""## {game_title}

这是一款备受期待的游戏大作！

### 游戏特色：
- 精美的画面和震撼的音效
- 丰富的游戏内容和剧情
- 多样化的游戏玩法
- 支持多人联机模式

### 玩家评价：
这款游戏凭借其出色的游戏设计和沉浸式的游戏体验，获得了玩家们的广泛好评。推荐指数：⭐⭐⭐⭐⭐

### 推荐理由：
如果你正在寻找一款高质量的游戏，这款绝对值得尝试。游戏的画面表现力、剧情深度和玩法多样性都达到了业界领先水平。"""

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
    
    def generate(self, prompt: str, **kwargs) -> str:
        if not self.api_key:
            raise ValueError("OpenAI API key not configured")
        
        client = self._get_client()
        
        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一位专业的游戏评测员和推荐专家。请用清晰、有吸引力的语言介绍游戏，突出游戏的特色和卖点。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=kwargs.get("max_tokens", 1000),
                temperature=kwargs.get("temperature", 0.7)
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
