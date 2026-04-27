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
        keywords = _extract_keywords_from_description(description)
        
        specific_descriptors = {
            '动作': ['快节奏', '硬核', '爽快', '连击', '华丽'],
            '冒险': ['探索', '谜题', '神秘', '奇幻', '史诗'],
            '角色扮演': ['成长', '定制', '技能', '装备', '剧情'],
            '开放世界': ['自由', '广阔', '探索', '动态', '无缝'],
            '策略': ['战术', '战略', '运筹', '管理', '资源'],
            '恐怖': ['惊悚', '悬疑', '心理', '压抑', '生存'],
            '射击': ['精准', '快节奏', '战术', '多人', '竞技'],
            '休闲': ['轻松', '愉快', '简单', '治愈', '放松'],
            '模拟': ['真实', '经营', '管理', '建设', '养成']
        }
        
        descriptors = []
        for genre in genres.split(','):
            genre_lower = genre.strip().lower()
            for key, desc_list in specific_descriptors.items():
                if key in genre_lower:
                    descriptors.extend(desc_list)
                    break
        
        if not descriptors:
            descriptors = ['独特', '精彩', '创新', '有趣', '引人入胜']
        
        selected_descriptor = random.choice(descriptors)
        
        if keywords:
            keyword_str = '、'.join(random.sample(keywords, min(2, len(keywords))))
            templates = [
                f"一款{selected_descriptor}的{genres}游戏，以{keyword_str}为核心特色",
                f"《{title}》：融合{keyword_str}的{genres}游戏",
                f"在{genres}类型中，以{keyword_str}为亮点的游戏",
            ]
            return random.choice(templates)
        
        templates = [
            f"《{title}》：一款{selected_descriptor}的{genres}游戏",
            f"在{genres}类型中，《{title}》带来了{selected_descriptor}的体验",
            f"《{title}》：为{genres}爱好者打造的{selected_descriptor}游戏",
        ]
        return random.choice(templates)
    
    def _generate_core_features(self, title: str, genres: List[str], description: str) -> List[str]:
        base_features = []
        keywords = _extract_keywords_from_description(description)
        
        genre_features = {
            '动作': [
                '【战斗系统】：连招机制设计独特，支持多种战斗风格切换',
                '【武器系统】：多样化武器选择，每种武器都有专属的攻击模式和升级路线',
                '【Boss战】：史诗级Boss设计，需要运用不同的战术策略',
                '【打击感】：物理反馈真实，每一次攻击都有独特的视觉和听觉效果'
            ],
            '冒险': [
                '【谜题设计】：多层级谜题机关，需要结合环境和道具才能解开',
                '【地图探索】：区域式地图设计，每个区域都有独特的主题和隐藏内容',
                '【角色互动】：多样化NPC角色，每个角色都有独立的故事线和任务',
                '【剧情分支】：关键选择会影响后续剧情发展和最终结局'
            ],
            '角色扮演': [
                '【角色定制】：多维度角色创建系统，支持外貌、技能、背景故事定制',
                '【技能系统】：树状技能架构，支持多种流派发展路线',
                '【装备系统】：稀有度、套装效果、词缀系统，装备组合策略多样',
                '【世界交互】：玩家行为会影响游戏世界的状态和NPC关系'
            ],
            '开放世界': [
                '【无缝地图】：无加载区域设计，支持从地面到地下的连续探索',
                '【动态世界】：实时天气、昼夜循环、NPC日程系统',
                '【隐藏内容】：大量未标记地点、随机事件、环境谜题',
                '【任务系统】：主线、支线、随机事件、世界事件多层级任务设计'
            ],
            '策略': [
                '【战术系统】：回合制/即时战术混合，支持暂停规划',
                '【资源管理】：多资源类型，需要平衡发展和军事投入',
                '【势力系统】：多个AI势力，各有独特的发展策略和外交关系',
                '【技术树】：多层级科技研发，支持不同的胜利路线'
            ],
            '恐怖': [
                '【氛围营造】：通过音效、光影、环境设计营造心理压迫感',
                '【惊吓机制】：脚本化惊吓和随机恐怖事件结合',
                '【资源限制】：弹药、生命值、补给品稀缺，增加生存压力',
                '【悬疑剧情】：碎片化叙事，通过环境细节逐渐揭示真相'
            ],
            '射击': [
                '【武器手感】：每把武器都有独特的后坐力、射速和伤害模式',
                '【战术场景】：从室内CQB到开阔战场的多样化战斗环境',
                '【配件系统】：瞄具、枪口、弹匣、枪托等可定制配件',
                '【战斗节奏】：快节奏交火，需要快速判断和反应'
            ],
            '休闲': [
                '【操作设计】：简化控制，支持单手或触摸操作',
                '【节奏控制】：无强制时间限制，可按自己的节奏游玩',
                '【收集系统】：丰富的可收集物品，包含稀有度和成就设计',
                '【社交元素】：支持好友互动、排行榜、分享功能'
            ],
            '模拟': [
                '【模拟深度】：多系统联动，一个决策可能影响多个方面',
                '【经营元素】：收入、支出、扩张、优化等经营决策',
                '【成长曲线】：从简单到复杂的渐进式解锁系统',
                '【自由度】：支持多种玩法风格和目标取向'
            ]
        }
        
        for genre in genres:
            genre_lower = genre.lower()
            for key, features in genre_features.items():
                if key.lower() in genre_lower or genre_lower in key.lower():
                    base_features.extend(features)
                    break
        
        if keywords:
            for kw in keywords[:3]:
                if '战斗' in kw or '攻击' in kw:
                    base_features.append(f"【{kw}系统】：支持多样化的{kw}方式和策略")
                elif '探索' in kw:
                    base_features.append(f"【{kw}机制】：支持多区域{kw}和隐藏内容发现")
                elif '建造' in kw:
                    base_features.append(f"【{kw}系统】：支持自定义{kw}和设施规划")
                elif '解谜' in kw:
                    base_features.append(f"【{kw}设计】：多层级{kw}机关，需要结合环境和道具")
        
        if not base_features:
            base_features = [
                f"【核心玩法】：《{title}》的核心游戏体验",
                f"【特色系统】：独特的游戏机制和设计",
                f"【内容丰富度】：多样化的游戏内容和活动",
                f"【用户体验】：精心设计的操作和反馈系统"
            ]
        
        num_features = random.randint(3, 5)
        return random.sample(base_features, min(num_features, len(base_features)))
    
    def _generate_story_overview(self, title: str, genres: List[str], description: str) -> str:
        keywords = _extract_keywords_from_description(description)
        
        if description and len(description) > 50:
            cleaned_desc = description.replace('精美的画面表现', '精心设计的视觉呈现')
            cleaned_desc = cleaned_desc.replace('震撼的音效设计', '独特的音频体验')
            cleaned_desc = cleaned_desc.replace('引人入胜的剧情', '精心编排的故事')
            cleaned_desc = cleaned_desc.replace('丰富的游戏内容', '多样化的游戏体验')
            return cleaned_desc[:250] + ('...' if len(description) > 250 else '')
        
        genre_stories = {
            '动作': f"《{title}》的故事发生在一个充满危险与机遇的世界。玩家扮演的角色需要运用智慧与力量，在各种挑战中生存并成长。随着故事的推进，更多关于这个世界的真相将逐渐浮出水面。",
            '冒险': f"在《{title}》的世界中，一段非凡的旅程正等待着你。从你踏上冒险之路的那一刻起，每一个决定都可能改变故事的走向。结识各种独特的角色，解开埋藏已久的谜团，探索未知的领域。",
            '角色扮演': f"《{title}》讲述了一个关于身份与命运的故事。作为一名初入这个世界的冒险者，你将如何选择自己的道路？是成为正义的化身，还是选择自己独特的生存方式？你的每一个选择都在书写属于你的故事。",
            '开放世界': f"《{title}》的世界广阔而充满可能性。从繁华的都市到偏远的荒野，从古老的遗迹到危险的秘境，每一处都有其独特的故事等待被发现。你可以选择追随主线，也可以自由探索，发现只属于你的冒险。",
            '策略': f"在《{title}》的世界中，每一个决策都至关重要。作为一方势力的领导者，你需要平衡发展与扩张、战争与和平。面对复杂的局势和多变的盟友关系，你的智慧与判断力将决定最终的结局。",
            '恐怖': f"《{title}》的故事充满了未知与悬念。在这个充满威胁的环境中，你必须保持警惕，寻找生存的希望。随着线索的逐渐收集，真相似乎越来越近，但恐惧也在不断加剧。你能在真相大白之前保持理智吗？",
            '射击': f"《{title}》的战场危机四伏。作为一名精英战士，你不仅需要精准的枪法，更需要冷静的头脑和快速的反应。每一场战斗都是生与死的考验，每一个决定都可能改变战局。准备好迎接挑战了吗？",
            '休闲': f"《{title}》为玩家提供了一个远离日常烦恼的空间。在这里，你可以按照自己的节奏生活，种植、建造、收集、社交，每一刻都充满着轻松与愉悦。这是一个属于你的、不受时间束缚的小世界。",
            '模拟': f"《{title}》让你有机会从零开始构建属于自己的世界。无论是经营一家店铺、建设一座城市还是管理一个王国，你的每一个决策都将影响这个世界的发展。看着你的努力逐渐开花结果，这是一种独特的满足感。"
        }
        
        for genre in genres:
            genre_lower = genre.lower()
            for key, story in genre_stories.items():
                if key.lower() in genre_lower or genre_lower in key.lower():
                    return story
        
        return f"《{title}》为玩家呈现了一个独特的游戏世界。在这个世界中，你将经历各种挑战与机遇，每一个选择都可能改变你的旅程。准备好开始探索了吗？"
    
    def _generate_gameplay_highlights(self, title: str, genres: List[str], description: str) -> List[str]:
        base_highlights = []
        keywords = _extract_keywords_from_description(description)
        
        genre_highlights = {
            '动作': [
                '【战斗系统】：支持多种战斗风格切换，每种风格都有独特的连招和技能树',
                '【武器多样性】：从近战到远程，每种武器类型都有深度的使用技巧',
                '【敌人设计】：不同类型的敌人需要不同的战术策略',
                '【技能升级】：通过战斗获得技能点，自由选择强化方向'
            ],
            '冒险': [
                '【谜题机制】：多层次的谜题设计，需要结合环境和道具才能解开',
                '【地图探索】：区域式解锁设计，每个区域都有独特的主题和挑战',
                '【角色互动】：多样化的NPC角色，每个角色都有独立的故事线',
                '【道具系统】：收集和使用各种独特道具，推进剧情和解决谜题'
            ],
            '角色扮演': [
                '【角色创建】：多维度的角色定制，包括外貌、背景故事和初始技能',
                '【技能树】：分支式技能系统，支持多种流派发展',
                '【装备系统】：稀有度、词缀、套装效果，装备组合策略多样',
                '【关系系统】：与NPC建立不同类型的关系，影响剧情和可用任务'
            ],
            '开放世界': [
                '【自由探索】：无强制任务顺序，可以按自己的节奏体验',
                '【动态世界】：时间、天气、NPC日程等动态元素',
                '【隐藏内容】：大量未标记地点、随机事件和环境谜题',
                '【任务系统】：主线、支线、随机事件多层级任务设计'
            ],
            '策略': [
                '【战术层面】：回合制与实时机制结合，支持暂停规划',
                '【资源管理】：多类型资源，需要平衡发展各方面需求',
                '【势力系统】：多个AI势力，各有独特的发展策略和外交倾向',
                '【胜利条件】：支持多种胜利路线，需要长期战略规划'
            ],
            '恐怖': [
                '【氛围营造】：通过视听设计和环境叙事营造心理压迫感',
                '【资源稀缺】：弹药、生命值、补给品等资源有限，增加紧张感',
                '【叙事方式】：碎片化叙事，通过环境细节和文档揭示真相',
                '【生存机制】：需要管理生命值、理智值等多个生存维度'
            ],
            '射击': [
                '【武器手感】：每把武器都有独特的后坐力模式和射击节奏',
                '【配件系统】：瞄具、枪口、弹匣、枪托等可定制配件',
                '【战斗场景】：从室内近距离到室外远距离的多样化环境',
                '【敌人AI】：不同类型敌人有不同的行为模式和战术'
            ],
            '休闲': [
                '【操作设计】：简化控制方案，降低入门门槛',
                '【节奏控制】：无强制时间限制，可按自己的节奏游玩',
                '【收集系统】：多层次的可收集内容，包含稀有度和成就设计',
                '【社交元素】：支持好友互动、礼物系统和排行榜'
            ],
            '模拟': [
                '【系统深度】：多个相互影响的系统，一个决策影响多个方面',
                '【经营元素】：收入、支出、扩张、优化等多维度经营决策',
                '【成长曲线】：从简单到复杂的渐进式系统解锁',
                '【玩法多样性】：支持多种不同的目标取向和游玩风格'
            ]
        }
        
        for genre in genres:
            genre_lower = genre.lower()
            for key, highlights in genre_highlights.items():
                if key.lower() in genre_lower or genre_lower in key.lower():
                    base_highlights.extend(highlights)
                    break
        
        if keywords:
            for kw in keywords[:2]:
                if '战斗' in kw or '攻击' in kw:
                    base_highlights.append(f"【{kw}机制】：支持多样化的{kw}方式和战术选择")
                elif '探索' in kw:
                    base_highlights.append(f"【{kw}系统】：多区域{kw}，包含隐藏内容和秘密地点")
                elif '建造' in kw:
                    base_highlights.append(f"【{kw}系统】：支持自定义{kw}和设施规划")
                elif '解谜' in kw:
                    base_highlights.append(f"【{kw}设计】：多层级{kw}，需要结合环境和道具")
        
        if not base_highlights:
            base_highlights = [
                f"【核心玩法】：《{title}》的主要游戏体验",
                f"【特色系统】：独特的游戏机制和设计亮点",
                f"【内容多样性】：多样化的游戏活动和挑战",
                f"【用户体验】：精心设计的操作和反馈系统"
            ]
        
        num_highlights = random.randint(3, 5)
        return random.sample(base_highlights, min(num_highlights, len(base_highlights)))
    
    def _generate_target_audience(self, title: str, genres: List[str], user_preference: str) -> List[str]:
        audiences = []
        
        genre_audience_map = {
            '动作': [
                '喜欢挑战操作极限的玩家 - 游戏的战斗系统需要精准的时机把握',
                '快节奏游戏爱好者 - 战斗节奏紧凑，需要快速反应',
                '连招爱好者 - 支持多种连击组合和战斗风格'
            ],
            '冒险': [
                '谜题解谜爱好者 - 多层级的谜题设计需要动脑思考',
                '故事驱动型玩家 - 注重剧情发展和角色塑造',
                '探索型玩家 - 喜欢发现隐藏内容和秘密'
            ],
            '角色扮演': [
                '角色养成爱好者 - 支持角色定制和技能发展',
                '剧情深度追求者 - 注重世界观和角色关系网',
                '选择取向玩家 - 喜欢通过选择影响故事走向'
            ],
            '开放世界': [
                '自由探索型玩家 - 不喜欢被任务强制约束',
                '内容发现者 - 享受寻找隐藏地点和彩蛋',
                '沙盒爱好者 - 喜欢按自己的方式体验游戏'
            ],
            '策略': [
                '思考型玩家 - 喜欢规划和制定长期战略',
                '资源管理爱好者 - 享受优化资源分配的过程',
                '战术大师 - 喜欢在战场上运筹帷幄'
            ],
            '恐怖': [
                '心理恐怖爱好者 - 享受悬疑和氛围营造',
                '生存挑战追求者 - 喜欢资源有限的紧张感',
                '悬疑剧情爱好者 - 喜欢通过线索逐渐揭示真相'
            ],
            '射击': [
                '精准射击玩家 - 享受瞄准和爆头的成就感',
                '战术射击爱好者 - 喜欢利用掩体和团队配合',
                '快节奏反应玩家 - 享受激烈的交火体验'
            ],
            '休闲': [
                '轻松娱乐玩家 - 不想承受过多压力',
                '碎片化时间玩家 - 随时可以开始和结束',
                '收集养成爱好者 - 享受收集和成长的过程'
            ],
            '模拟': [
                '经营管理爱好者 - 喜欢规划和发展事业',
                '建设型玩家 - 享受从无到有的建造过程',
                '模拟体验者 - 喜欢体验不同的生活或职业'
            ]
        }
        
        for genre in genres:
            genre_lower = genre.lower()
            for key, audience_list in genre_audience_map.items():
                if key.lower() in genre_lower or genre_lower in key.lower():
                    audiences.extend(audience_list)
                    break
        
        if not audiences:
            audiences = [
                f'《{title}》类型游戏的爱好者',
                f'关注{genres}类型新作的玩家',
                f'寻找新游戏体验的玩家'
            ]
        
        if user_preference:
            audiences.append(f'对「{user_preference}」感兴趣的玩家 - 游戏中的相关元素可能符合你的期待')
        
        num_audience = random.randint(3, 5)
        return random.sample(audiences, min(num_audience, len(audiences)))
    
    def _generate_recommendation_reason(self, title: str, genres: str, user_preference: str, review: str, score: str) -> str:
        base_parts = []
        
        base_parts.append(f"《{title}》作为一款{genres}游戏")
        
        genre_characteristics = {
            '动作': '在战斗系统设计上有其独到之处',
            '冒险': '通过精心设计的谜题和探索元素提供独特体验',
            '角色扮演': '通过角色成长和剧情发展来吸引玩家',
            '开放世界': '以自由探索和丰富的隐藏内容为主要亮点',
            '策略': '通过深度的战术系统和资源管理提供挑战',
            '恐怖': '通过氛围营造和悬疑剧情带来紧张体验',
            '射击': '通过精准的射击手感和战术场景提供刺激体验',
            '休闲': '以轻松愉快的玩法和低压力设计吸引玩家',
            '模拟': '通过深度的经营管理系统提供沉浸式体验'
        }
        
        has_characteristic = False
        for genre_key, characteristic in genre_characteristics.items():
            if genre_key in genres.lower():
                base_parts.append(characteristic)
                has_characteristic = True
                break
        
        if not has_characteristic:
            base_parts.append('提供了独特的游戏体验')
        
        if user_preference:
            base_parts.append(f"，如果你对「{user_preference}」感兴趣")
            base_parts.append("，这款游戏的相关设计可能会符合你的期待")
        
        if review:
            base_parts.append(f"。该游戏获得了「{review}」的评价")
        
        if score:
            base_parts.append(f"，评分达到{score}")
        
        base_parts.append("，可以考虑尝试")
        
        return ''.join(base_parts) + '。'
    
    def _generate_technical_performance(self, title: str, genres: List[str]) -> List[str]:
        performances = []
        
        genre_technical = {
            '动作': [
                '【战斗帧率】：战斗场景帧率稳定，确保操作流畅',
                '【碰撞检测】：碰撞判定精准，提升战斗真实感',
                '【特效处理】：战斗特效表现到位，不影响游戏体验'
            ],
            '冒险': [
                '【加载优化】：场景加载时间合理，保持探索节奏',
                '【环境交互】：与环境的交互响应及时',
                '【光影效果】：场景光影营造氛围到位'
            ],
            '角色扮演': [
                '【角色渲染】：角色模型细节表现良好',
                '【动画系统】：角色动画流畅自然',
                '【UI设计】：界面布局合理，信息呈现清晰'
            ],
            '开放世界': [
                '【无缝加载】：地图区域过渡自然，减少等待',
                '【视野距离】：远景绘制距离合理，保持沉浸感',
                '【动态元素】：天气和时间系统运行流畅'
            ],
            '策略': [
                '【AI系统】：敌人AI行为逻辑合理',
                '【路径规划】：单位移动路径计算高效',
                '【界面响应】：操作指令响应及时'
            ],
            '恐怖': [
                '【音频设计】：音效和配乐营造氛围到位',
                '【阴影处理】：阴影效果增强恐怖感',
                '【加载时机】：惊吓时刻加载流畅，不打断体验'
            ],
            '射击': [
                '【武器手感】：射击后坐力和弹道表现真实',
                '【命中反馈】：命中反馈及时明确',
                '【场景破坏】：可破坏元素物理表现合理'
            ],
            '休闲': [
                '【操作流畅度】：操作简单易懂，响应及时',
                '【资源占用】：资源占用合理，运行稳定',
                '【界面设计】：界面友好，引导清晰'
            ],
            '模拟': [
                '【系统性能】：多系统联动运行稳定',
                '【数据处理】：游戏数据计算高效',
                '【UI信息】：信息呈现清晰，管理便捷'
            ]
        }
        
        for genre in genres:
            genre_lower = genre.lower()
            for key, tech_list in genre_technical.items():
                if key.lower() in genre_lower or genre_lower in key.lower():
                    performances.extend(tech_list)
                    break
        
        if not performances:
            performances = [
                f'【运行稳定性】：《{title}》运行稳定',
                f'【操作响应】：操作响应及时',
                f'【界面设计】：界面布局合理',
                f'【加载性能】：加载时间合理'
            ]
        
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

GENERIC_PHRASES_TO_AVOID = [
    '精美的画面表现', '震撼的音效设计', '丰富的游戏内容',
    '引人入胜的剧情', '多样化的游戏玩法', '创新机制',
    '流畅的操作体验', '优秀的游戏优化', '广阔的游戏世界',
    '隐藏的秘密和宝藏', '紧张刺激的战斗', '丰富多样的任务',
    '收集资源，升级角色', '高品质游戏作品', '沉浸式游戏体验',
    '精彩故事和角色塑造', '表现出色', '达到较高水平',
    '绝对值得一试', '不可错过'
]

def _check_generic_phrases(text: str) -> List[str]:
    found_phrases = []
    if not text:
        return found_phrases
    
    text_lower = text.lower()
    for phrase in GENERIC_PHRASES_TO_AVOID:
        if phrase.lower() in text_lower:
            found_phrases.append(phrase)
    
    return found_phrases

def _analyze_description_quality(text: str, game_info: Dict[str, Any]) -> Dict[str, Any]:
    result = {
        'has_generic_phrases': [],
        'references_official_description': False,
        'references_game_title': False,
        'references_genres': False,
        'is_specific_enough': True,
        'issues': []
    }
    
    result['has_generic_phrases'] = _check_generic_phrases(text)
    
    title = game_info.get('title', '')
    description = game_info.get('description', '')
    genres = game_info.get('genres', [])
    
    if title and title.lower() in text.lower():
        result['references_game_title'] = True
    
    if description:
        key_phrases_from_desc = [p for p in description.split('。') if len(p) > 10]
        for phrase in key_phrases_from_desc:
            if phrase.lower() in text.lower() and len(phrase) > 15:
                result['references_official_description'] = True
                break
    
    for genre in genres:
        if genre.lower() in text.lower():
            result['references_genres'] = True
            break
    
    if result['has_generic_phrases']:
        result['is_specific_enough'] = False
        result['issues'].append(f'发现空泛词汇: {", ".join(result["has_generic_phrases"])}')
    
    if not result['references_game_title'] and not result['references_genres']:
        result['issues'].append('未引用游戏名称或类型')
    
    if description and not result['references_official_description']:
        result['issues'].append('未基于官方简介内容展开')
    
    return result

def _extract_keywords_from_description(description: str) -> List[str]:
    if not description:
        return []
    
    keywords = []
    
    game_keywords = [
        '战斗', '探索', '建造', '解谜', '收集', '升级', '策略', '生存',
        '开放世界', '多人', '单人', '合作', '竞技', '模拟', '角色扮演',
        '动作', '冒险', '射击', '策略', '卡牌', '棋牌', '体育', '竞速',
        '回合制', '即时', '沙盒', '像素', '3D', '2D', 'VR',
        '剧情', '故事', '角色', '技能', '装备', '武器', '地图',
        '任务', '副本', 'Boss', '成就', '奖杯', '皮肤', 'DLC',
        '物理引擎', '光影效果', '音效', '配乐', '优化', '帧率'
    ]
    
    description_lower = description.lower()
    for kw in game_keywords:
        if kw in description_lower:
            keywords.append(kw)
    
    return keywords

STRUCTURED_SECTIONS = {
    'game_title': {
        'name': '游戏标题',
        'prompt_template': '''请用一句话概括《{title}》的核心定位，类似于副标题的形式。

【游戏名称：{title}
游戏类型：{genres}
官方简介：{description}

【重要要求】
1. 必须结合游戏名称和游戏类型来描述
2. 如果有官方简介的话，必须从官方简介中提取核心卖点
3. 不要使用空泛的词汇，要具体描述这款游戏的独特之处
4. 例如：不是"一款精彩的动作冒险游戏"，而是"一款以中世纪为背景的硬核魂系动作游戏"

请直接输出一句话，不要使用任何格式标记。''',
        'max_tokens': 80,
        'fallback': '一款{genres}类型的游戏'
    },
    'core_features': {
        'name': '游戏特色',
        'prompt_template': '''请分析《{title}》的核心特色和卖点，用3-5个要点列出。

【游戏信息】
游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
玩家评价：{review}
发布日期：{release_date}
价格：{price}

【关键分析指导】
1. 如果有官方简介时，必须从官方简介中提取具体的特色内容
2. 如果有玩家评价，必须结合评价内容来描述特色
3. 每个特色都要具体描述，说明"是什么"以及"为什么特别"
4. 必须避免使用以下空泛词汇：精美的画面、震撼的音效、丰富的内容、创新机制、流畅操作等
5. 不要使用模板化语言，要根据这款游戏的具体信息来描述

【输出要求】
- 以Markdown列表形式输出（- 开头）
- 每个要点用"【特色名称】：具体描述"的格式
- 例如："【战斗系统】：采用独特的慢动作机制，玩家可以在战斗中暂停并规划下一步行动"
- 每个要点必须具体，不能笼统''',
        'max_tokens': 500,
        'fallback': [
            '独特的游戏机制',
            '精心设计的关卡',
            '富有创意的',
            '别具一格的'
        ]
    },
    'story_overview': {
        'name': '剧情概述',
        'prompt_template': '''请根据以下信息，为《{title}》撰写一段引人入胜的剧情概述。

【游戏信息】
游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
发布日期：{release_date}

【写作指导】
1. 如果有官方简介，必须基于官方简介的内容来展开描述
2. 不要凭空编造剧情，只能基于提供的信息进行合理的扩展和润色
3. 要描述具体的故事背景或核心冲突，但不要剧透关键剧情
4. 可以提到主要角色或游戏世界的设定
5. 保持100-200字左右，激发玩家的好奇心

【重要要求】
- 不要使用模板化语言，如"充满奇幻色彩的游戏世界"、"激动人心的冒险旅程"
- 要具体描述，例如：不是"玩家将踏上冒险旅程"，而是"玩家扮演一名失忆的雇佣兵，在末世废土中寻找自己的过去"
- 如果官方简介为空，请基于游戏类型和名称进行合理的推测，但要注明是推测''',
        'max_tokens': 300,
        'fallback': '这是一款{genres}类型的游戏。'
    },
    'gameplay_highlights': {
        'name': '玩法亮点',
        'prompt_template': '''请分析《{title}》的核心玩法机制，列出3-5个主要的玩法亮点。

【游戏信息】
游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
玩家评价：{review}

【分析指导】
1. 如果有官方简介，必须从官方简介中提取具体的玩法信息
2. 如果有玩家评价，必须结合评价内容来描述玩法
3. 每个玩法亮点要具体描述"玩家在游戏中具体会做什么
4. 必须避免使用空泛词汇：探索广阔世界、紧张刺激战斗、丰富多样任务等模板化描述
5. 要根据游戏类型来推测具体的玩法机制

【输出要求】
- 以Markdown列表形式输出（- 开头）
- 每个要点用"【玩法名称】：具体说明"的格式
- 例如："【时间回溯机制】：玩家可以通过特殊能力回溯时间改变过去的决策，创造多种不同的时间线"
- 让玩家明白"我在游戏里具体会做什么"''',
        'max_tokens': 500,
        'fallback': [
            '独特的游戏机制',
            '精心设计的关卡',
            '富有创意的互动',
            '别具一格的体验'
        ]
    },
    'target_audience': {
        'name': '适合人群',
        'prompt_template': '''请分析《{title}》最适合什么样的玩家群体。

【游戏信息】
游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
价格：{price}
玩家评价：{review}
评分：{score}

【分析指导】
1. 必须结合游戏的具体信息来分析
2. 如果有价格信息，可以考虑价格因素（如价格较高适合有预算的玩家，价格较低适合休闲玩家）
3. 如果有评分或评价，可以结合评价来判断目标人群
4. 每个适合人群要说明"为什么适合"，基于游戏的具体特点

【输出要求】
- 列出3-5类最适合的玩家类型
- 格式："具体玩家类型 - 原因说明"
- 例如："魂系游戏爱好者 - 游戏采用类似《黑暗之魂》的高难度战斗机制，适合追求挑战的玩家"
- 不要使用模板化描述，如"喜欢{genres}类型游戏的玩家"，要具体化''',
        'max_tokens': 300,
        'fallback': [
            '喜欢{genres}类型的玩家',
            '追求游戏品质的玩家',
            '享受游戏体验的玩家'
        ]
    },
    'recommendation_reason': {
        'name': '推荐理由',
        'prompt_template': '''请为《{title}》撰写一段100-150字的推荐理由，突出为什么玩家应该尝试这款游戏。

【游戏信息】
游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
发布日期：{release_date}
价格：{price}
评分：{score}
玩家评价：{review}
用户偏好：{user_preference}

【写作指导】
1. 必须结合游戏的具体信息，不能凭空编造
2. 如果有官方简介，必须引用官方简介中的核心卖点
3. 如果有价格信息，可以考虑性价比因素
4. 如果有评分或评价，必须引用作为推荐依据
5. 如果有用户偏好，必须结合用户偏好来推荐
6. 要说明"这款游戏与同类游戏相比有什么独特之处"
7. 保持100-150字左右

【重要要求】
- 不要使用模板化语言，如"表现出色"、"达到较高水平"、"绝对值得一试"
- 要具体说明推荐的理由，例如：不是"这款游戏表现出色"，而是"这款游戏在{genres}类型中以独特的时间回溯机制脱颖而出"
- 如果信息不足时，可以基于游戏类型进行合理的推测''',
        'max_tokens': 250,
        'fallback': '这是一款{genres}类型的游戏。'
    },
    'technical_performance': {
        'name': '技术表现',
        'prompt_template': '''请从技术角度评价《{title}》的表现。

【游戏信息】
游戏名称：{title}
游戏类型：{genres}
官方简介：{description}
玩家评价：{review}
发布日期：{release_date}

【分析指导】
1. 如果有玩家评价，必须结合评价内容来描述技术表现
2. 如果有发布日期，可以考虑游戏所处时代的技术水平
3. 要基于游戏类型来推测可能的技术特点
4. 不要使用空泛词汇：精美画面、震撼音效、流畅体验等模板化描述

【输出要求】
- 列出3-4个技术方面的特点或亮点
- 以Markdown列表形式输出
- 例如："【物理引擎】：采用先进的物理引擎，物体之间的碰撞和交互效果真实"
- 要具体描述技术特点，而非笼统赞美''',
        'max_tokens': 200,
        'fallback': [
            '游戏引擎支持',
            '画面渲染技术',
            '音效处理系统',
            '优化性能表现'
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
        has_description = bool(description and description.strip())
        has_review = bool(review and review.strip())
        has_score = bool(score and score.strip())
        has_user_preference = bool(user_preference and user_preference.strip())
        
        prompt_parts = []
        
        prompt_parts.append(f"""【角色设定】
你是一位专业的游戏分析师和推荐者，擅长从有限的信息中提取游戏的独特价值并进行个性化推荐。

【核心原则】
1. **必须基于实际信息**：如果有官方简介、玩家评价或评分，必须引用这些实际信息，不能凭空编造
2. **禁止模板化语言**：绝对不能使用空泛的赞美词汇
3. **具体化描述**：所有描述都要有具体内容，不能笼统
4. **个性化**：每款游戏的描述都应该独特，不能与其他游戏雷同

【绝对禁止使用的词汇】
精美的画面表现、震撼的音效设计、丰富的游戏内容、引人入胜的剧情、
多样化的游戏玩法、创新机制、流畅的操作体验、优秀的游戏优化、
广阔的游戏世界、隐藏的秘密和宝藏、紧张刺激的战斗、丰富多样的任务、
收集资源，升级角色、高品质游戏作品、沉浸式游戏体验、
精彩故事和角色塑造、表现出色、达到较高水平、绝对值得一试""")
        
        prompt_parts.append(f"\n【游戏信息分析】")
        
        prompt_parts.append(f"""
【游戏基本信息】
- 游戏名称：《{title}》
- 游戏类型：{genres}
- 发布日期：{release_date if release_date and release_date != '未知' else '未知'}""")
        
        if price and price != 'N/A':
            prompt_parts.append(f"- 价格：{price}")
        
        if source:
            prompt_parts.append(f"- 来源平台：{source}")
        
        if has_description:
            prompt_parts.append(f"\n【官方简介（非常重要！必须基于此内容展开）】")
            prompt_parts.append(description)
            prompt_parts.append("""
【分析要求】
请仔细阅读以上官方简介，提取其中的关键信息：
1. 游戏的核心玩法机制是什么？
2. 游戏的主要特色或创新点在哪里？
3. 游戏的故事背景或世界观是什么？
4. 有哪些独特的游戏元素？

在后续的所有描述中，必须引用或基于官方简介中的实际内容。""")
        
        if has_review:
            prompt_parts.append(f"\n【玩家评价】：{review}")
            prompt_parts.append("请在描述中结合玩家评价的内容。")
        
        if has_score:
            prompt_parts.append(f"\n【评分】：{score}")
            prompt_parts.append("如果评分较高，可以作为推荐的依据。")
        
        if has_user_preference:
            prompt_parts.append(f"\n【用户偏好】：{user_preference}")
            prompt_parts.append("请在推荐理由中结合用户偏好进行个性化推荐。")
        
        prompt_parts.append("""
【输出格式要求】
请严格按照以下7个部分输出内容，每个部分使用指定的标题：

## 🎮 游戏简介
用一句话概括《""" + title + f"""》的核心定位，类似于副标题的形式。
要求：
- 必须结合游戏名称和游戏类型
{"- 必须从官方简介中提取核心卖点" if has_description else "- 基于游戏类型进行合理推测"}
- 不要使用空泛词汇，要具体描述独特之处
- 示例：不是"一款精彩的动作冒险游戏"，而是"一款以中世纪为背景的硬核魂系动作游戏"

## ✨ 游戏特色
列出3-5个核心特色和卖点，每个特色用Markdown列表项（- 开头）。
要求：
{"1. 必须从官方简介中提取具体的特色内容" if has_description else "1. 基于游戏类型进行合理推测"}
{"2. 如果有玩家评价，必须结合评价内容" if has_review else ""}
3. 每个特色都要具体描述，说明"是什么"以及"为什么特别"
4. 格式：- 【特色名称】：具体描述
5. 示例：- 【战斗系统】：采用独特的慢动作机制，玩家可以在战斗中暂停并规划下一步行动
6. 禁止使用任何空泛词汇

## 📖 剧情概述
用100-200字描述游戏的故事背景和核心剧情。
要求：
{"1. 必须基于官方简介的内容展开" if has_description else "1. 基于游戏类型进行合理推测"}
2. 不要凭空编造，只能基于提供的信息进行合理扩展和润色
3. 要描述具体的故事背景或核心冲突，但不要剧透关键剧情
4. 不要使用模板化语言，如"充满奇幻色彩的游戏世界"、"激动人心的冒险旅程"
5. 要具体描述，例如：不是"玩家将踏上冒险旅程"，而是"玩家扮演一名失忆的雇佣兵，在末世废土中寻找自己的过去"
6. 如果官方简介为空，请基于游戏类型和名称进行合理的推测

## 🎯 玩法亮点
列出3-5个主要的玩法机制和游戏体验，每个用Markdown列表项。
要求：
{"1. 必须从官方简介中提取具体的玩法信息" if has_description else "1. 基于游戏类型进行合理推测"}
{"2. 如果有玩家评价，必须结合评价内容" if has_review else ""}
3. 每个玩法亮点要具体描述"玩家在游戏中具体会做什么"
4. 格式：- 【玩法名称】：具体说明
5. 示例：- 【时间回溯机制】：玩家可以通过特殊能力回溯时间改变过去的决策，创造多种不同的时间线
6. 让玩家明白"我在游戏里具体会做什么"
7. 禁止使用空泛词汇

## 👥 适合人群
列出3-5类最适合的玩家类型，每个类型简要说明原因。
要求：
1. 必须结合游戏的具体信息来分析
{"2. 如果有价格信息，可以考虑价格因素（如价格较高适合有预算的玩家，价格较低适合休闲玩家）" if price and price != 'N/A' else ""}
{"3. 如果有评分或评价，可以结合评价来判断目标人群" if has_score or has_review else ""}
4. 每个适合人群要说明"为什么适合"，基于游戏的具体特点
5. 格式：具体玩家类型 - 原因说明
6. 示例：魂系游戏爱好者 - 游戏采用类似《黑暗之魂》的高难度战斗机制，适合追求挑战的玩家
7. 不要使用模板化描述，如"喜欢{genres}类型游戏的玩家"，要具体化

## 💡 推荐理由
用100-150字给出有说服力的推荐理由。
要求：
1. 必须结合游戏的具体信息，不能凭空编造
{"2. 如果有官方简介，必须引用官方简介中的核心卖点" if has_description else ""}
{"3. 如果有价格信息，可以考虑性价比因素" if price and price != 'N/A' else ""}
{"4. 如果有评分或评价，必须引用作为推荐依据" if has_score or has_review else ""}
{"5. 如果有用户偏好，必须结合用户偏好来推荐" if has_user_preference else ""}
6. 要说明"这款游戏与同类游戏相比有什么独特之处"
7. 不要使用模板化语言，如"表现出色"、"达到较高水平"、"绝对值得一试"
8. 要具体说明推荐的理由

## 🎨 技术表现
列出3-4个技术方面的特点或亮点。
要求：
{"1. 如果有玩家评价，必须结合评价内容来描述技术表现" if has_review else ""}
{"2. 如果有发布日期，可以考虑游戏所处时代的技术水平" if release_date and release_date != '未知' else ""}
3. 要基于游戏类型来推测可能的技术特点
4. 格式：- 【技术名称】：具体说明
5. 示例：- 【物理引擎】：采用先进的物理引擎，物体之间的碰撞和交互效果真实
6. 不要使用空泛词汇

【最终检查清单】
在完成所有内容后，请检查：
1. ✅ 是否使用了任何禁止的空泛词汇？（如有，请立即修改）
2. ✅ 每个部分的描述是否具体？
3. ✅ 是否基于提供的实际信息？（官方简介、评价、评分等）
4. ✅ 每个游戏的描述是否独特，不会与其他游戏雷同？
5. ✅ 是否使用了具体的示例而非笼统的赞美？

请开始输出：""")
        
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
