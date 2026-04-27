from .base_crawler import BaseCrawler
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

IGN_TOP_GAMES = {
    '动作': [
        {'title': '艾尔登法环', 'score': '10/10', 'genres': ['动作', '角色扮演', '开放世界'], 'description': 'FromSoftware的史诗级开放世界动作RPG，拥有广阔的地图和深度的战斗系统。', 'release_date': '2022年2月25日', 'url': 'https://www.ign.com/games/elden-ring'},
        {'title': '只狼：影逝二度', 'score': '9/10', 'genres': ['动作', '冒险'], 'description': 'FromSoftware的武士动作游戏，独特的忍义肢战斗系统和精彩的Boss战。', 'release_date': '2019年3月22日', 'url': 'https://www.ign.com/games/sekiro-shadows-die-twice'},
        {'title': '黑暗之魂3', 'score': '9/10', 'genres': ['动作', '角色扮演'], 'description': '魂系列的巅峰之作，紧张刺激的战斗和精心设计的关卡。', 'release_date': '2016年4月12日', 'url': 'https://www.ign.com/games/dark-souls-iii'},
        {'title': '战神：诸神黄昏', 'score': '10/10', 'genres': ['动作', '冒险', '角色扮演'], 'description': '北欧神话史诗的终章，震撼的战斗和感人的父子故事。', 'release_date': '2022年11月9日', 'url': 'https://www.ign.com/games/god-of-war-ragnarok'},
        {'title': '鬼泣5', 'score': '9.5/10', 'genres': ['动作'], 'description': '最爽快的动作游戏之一，三位主角各有独特的华丽战斗风格。', 'release_date': '2019年3月8日', 'url': 'https://www.ign.com/games/devil-may-cry-5'},
        {'title': '猎天使魔女2', 'score': '10/10', 'genres': ['动作'], 'description': '白金工作室的巅峰作品，行云流水的战斗和夸张的演出。', 'release_date': '2014年10月24日', 'url': 'https://www.ign.com/games/bayonetta-2'},
        {'title': '忍者龙剑传2', 'score': '9.5/10', 'genres': ['动作'], 'description': '硬核动作游戏的代表，快节奏的战斗和令人窒息的难度。', 'release_date': '2008年6月3日', 'url': 'https://www.ign.com/games/ninja-gaiden-2'},
        {'title': '合金装备4', 'score': '10/10', 'genres': ['动作', '潜行', '战术射击'], 'description': '小岛秀夫的战术谍报系列终章，电影级叙事与游戏性的完美结合。', 'release_date': '2008年6月12日', 'url': 'https://www.ign.com/games/metal-gear-solid-4-guns-of-the-patriots'},
        {'title': '血源诅咒', 'score': '9/10', 'genres': ['动作', '角色扮演', '恐怖'], 'description': 'FromSoftware的维多利亚哥特风格动作RPG，快节奏的进攻型战斗。', 'release_date': '2015年3月24日', 'url': 'https://www.ign.com/games/bloodborne'},
        {'title': '毁灭战士：永恒', 'score': '9/10', 'genres': ['动作', '射击', '第一人称'], 'description': '最纯粹的FPS爽快感，高速移动和暴力美学的完美结合。', 'release_date': '2020年3月20日', 'url': 'https://www.ign.com/games/doom-eternal'},
    ],
    '冒险': [
        {'title': '塞尔达传说：王国之泪', 'score': '10/10', 'genres': ['动作', '冒险', '开放世界', '解谜'], 'description': '旷野之息的续作，究极的物理引擎和无限的创造力。', 'release_date': '2023年5月12日', 'url': 'https://www.ign.com/games/the-legend-of-zelda-tears-of-the-kingdom'},
        {'title': '塞尔达传说：旷野之息', 'score': '10/10', 'genres': ['动作', '冒险', '开放世界'], 'description': '重新定义开放世界的神作，自由探索和物理引擎的完美结合。', 'release_date': '2017年3月3日', 'url': 'https://www.ign.com/games/the-legend-of-zelda-breath-of-the-wild'},
        {'title': '最后生还者 第二部', 'score': '10/10', 'genres': ['动作', '冒险', '生存', '剧情'], 'description': '顽皮狗的叙事巅峰，深刻的主题和震撼的角色表演。', 'release_date': '2020年6月19日', 'url': 'https://www.ign.com/games/the-last-of-us-part-ii'},
        {'title': '神秘海域4', 'score': '10/10', 'genres': ['动作', '冒险', '第三人称'], 'description': '德雷克的最终冒险，电影级画面和精妙的关卡设计。', 'release_date': '2016年5月10日', 'url': 'https://www.ign.com/games/uncharted-4-a-thiefs-end'},
        {'title': '古墓丽影：暗影', 'score': '9/10', 'genres': ['动作', '冒险', '解谜'], 'description': '劳拉的起源三部曲终章，深入玛雅文明的惊险冒险。', 'release_date': '2018年9月14日', 'url': 'https://www.ign.com/games/shadow-of-the-tomb-raider'},
        {'title': '死亡搁浅', 'score': '9.5/10', 'genres': ['动作', '冒险', '开放世界'], 'description': '小岛秀夫的独特作品，重新连接破碎世界的"快递"之旅。', 'release_date': '2019年11月8日', 'url': 'https://www.ign.com/games/death-stranding'},
        {'title': '底特律：化身为人', 'score': '9/10', 'genres': ['冒险', '互动电影', '剧情'], 'description': '选择决定命运的互动电影，三个仿生人的故事交织。', 'release_date': '2018年5月25日', 'url': 'https://www.ign.com/games/detroit-become-human'},
        {'title': '巫师3：狂猎', 'score': '10/10', 'genres': ['动作', '冒险', '角色扮演', '开放世界'], 'description': 'CD Projekt Red的史诗之作，丰富的支线任务和精彩的故事。', 'release_date': '2015年5月19日', 'url': 'https://www.ign.com/games/the-witcher-3-wild-hunt'},
        {'title': '对马岛之魂', 'score': '9/10', 'genres': ['动作', '冒险', '开放世界'], 'description': '武士的壮丽冒险，美丽的景色和精彩的剑戟战斗。', 'release_date': '2020年7月17日', 'url': 'https://www.ign.com/games/ghost-of-tsushima'},
        {'title': '最终幻想7 重制版', 'score': '9/10', 'genres': ['动作', '冒险', '角色扮演'], 'description': '经典的完美重制，华丽的战斗和感人的故事。', 'release_date': '2020年4月10日', 'url': 'https://www.ign.com/games/final-fantasy-vii-remake'},
    ],
    '角色扮演': [
        {'title': '博德之门3', 'score': '10/10', 'genres': ['角色扮演', '回合制', '策略'], 'description': '拉瑞安工作室的巅峰作品，DND规则的完美电子游戏化。', 'release_date': '2023年8月3日', 'url': 'https://www.ign.com/games/baldurs-gate-3'},
        {'title': '艾尔登法环', 'score': '10/10', 'genres': ['动作', '角色扮演', '开放世界'], 'description': 'FromSoftware与乔治·R·R·马丁合作的史诗级开放世界动作RPG。', 'release_date': '2022年2月25日', 'url': 'https://www.ign.com/games/elden-ring'},
        {'title': '质量效应2', 'score': '9.5/10', 'genres': ['角色扮演', '动作', '第三人称射击'], 'description': 'BioWare的太空史诗，队友招募和自杀任务令人难忘。', 'release_date': '2010年1月26日', 'url': 'https://www.ign.com/games/mass-effect-2'},
        {'title': '龙腾世纪：起源', 'score': '9/10', 'genres': ['角色扮演', '策略'], 'description': 'BioWare的经典之作，深度的故事和战术战斗系统。', 'release_date': '2009年11月3日', 'url': 'https://www.ign.com/games/dragon-age-origins'},
        {'title': '最终幻想14', 'score': '9.5/10', 'genres': ['角色扮演', 'MMORPG'], 'description': '最成功的MMORPG之一，精彩的主线故事和丰富的内容。', 'release_date': '2013年8月27日', 'url': 'https://www.ign.com/games/final-fantasy-xiv-a-realm-reborn'},
        {'title': '女神异闻录5', 'score': '9.7/10', 'genres': ['角色扮演', '回合制', '模拟'], 'description': '心之怪盗团的华丽冒险，优秀的人设和精彩的剧情。', 'release_date': '2016年9月15日', 'url': 'https://www.ign.com/games/persona-5'},
        {'title': '勇者斗恶龙11', 'score': '9/10', 'genres': ['角色扮演', '回合制'], 'description': '经典日式RPG的巅峰，传统与现代的完美融合。', 'release_date': '2017年7月29日', 'url': 'https://www.ign.com/games/dragon-quest-xi'},
        {'title': '黑暗之魂', 'score': '9/10', 'genres': ['动作', '角色扮演'], 'description': '魂系列的原点，重新定义了动作RPG的难度和设计。', 'release_date': '2011年9月22日', 'url': 'https://www.ign.com/games/dark-souls'},
        {'title': '巫师3：狂猎', 'score': '10/10', 'genres': ['动作', '冒险', '角色扮演', '开放世界'], 'description': '波兰蠢驴的良心之作，猎魔人杰洛特的最终冒险。', 'release_date': '2015年5月19日', 'url': 'https://www.ign.com/games/the-witcher-3-wild-hunt'},
        {'title': '赛博朋克2077', 'score': '9/10', 'genres': ['角色扮演', '开放世界', '动作'], 'description': '夜之城的开放世界RPG，经过更新后成为真正的佳作。', 'release_date': '2020年12月10日', 'url': 'https://www.ign.com/games/cyberpunk-2077'},
    ],
    '开放世界': [
        {'title': '塞尔达传说：王国之泪', 'score': '10/10', 'genres': ['动作', '冒险', '开放世界', '解谜'], 'description': '究极的创造力，究极的自由，究极的开放世界。', 'release_date': '2023年5月12日', 'url': 'https://www.ign.com/games/the-legend-of-zelda-tears-of-the-kingdom'},
        {'title': '塞尔达传说：旷野之息', 'score': '10/10', 'genres': ['动作', '冒险', '开放世界'], 'description': '重新定义开放世界游戏，物理引擎驱动的无限可能。', 'release_date': '2017年3月3日', 'url': 'https://www.ign.com/games/the-legend-of-zelda-breath-of-the-wild'},
        {'title': '艾尔登法环', 'score': '10/10', 'genres': ['动作', '角色扮演', '开放世界'], 'description': '魂系开放世界的巅峰，广阔地图上的每一处都有惊喜。', 'release_date': '2022年2月25日', 'url': 'https://www.ign.com/games/elden-ring'},
        {'title': 'GTA5', 'score': '10/10', 'genres': ['动作', '冒险', '开放世界'], 'description': '洛圣都的完美模拟，三位主角的精彩故事和在线模式。', 'release_date': '2013年9月17日', 'url': 'https://www.ign.com/games/grand-theft-auto-v'},
        {'title': '荒野大镖客：救赎2', 'score': '10/10', 'genres': ['动作', '冒险', '开放世界'], 'description': 'R星的西部史诗，最逼真的开放世界和最动人的故事。', 'release_date': '2018年10月26日', 'url': 'https://www.ign.com/games/red-dead-redemption-2'},
        {'title': '巫师3：狂猎', 'score': '10/10', 'genres': ['动作', '冒险', '角色扮演', '开放世界'], 'description': '猎魔人杰洛特的开放世界冒险，精彩的支线任务。', 'release_date': '2015年5月19日', 'url': 'https://www.ign.com/games/the-witcher-3-wild-hunt'},
        {'title': '赛博朋克2077', 'score': '9/10', 'genres': ['角色扮演', '开放世界', '动作'], 'description': '夜之城的霓虹灯下，一段关于选择与改变的故事。', 'release_date': '2020年12月10日', 'url': 'https://www.ign.com/games/cyberpunk-2077'},
        {'title': '对马岛之魂', 'score': '9/10', 'genres': ['动作', '冒险', '开放世界'], 'description': '武士的开放世界冒险，美丽的景色和精彩的战斗。', 'release_date': '2020年7月17日', 'url': 'https://www.ign.com/games/ghost-of-tsushima'},
        {'title': '死亡搁浅', 'score': '9.5/10', 'genres': ['动作', '冒险', '开放世界'], 'description': '独特的开放世界体验，重新连接破碎的美国。', 'release_date': '2019年11月8日', 'url': 'https://www.ign.com/games/death-stranding'},
        {'title': '地平线：西之绝境', 'score': '9/10', 'genres': ['动作', '冒险', '开放世界', '角色扮演'], 'description': '埃洛伊的西部冒险，美丽的后启示录世界和精彩的故事。', 'release_date': '2022年2月18日', 'url': 'https://www.ign.com/games/horizon-forbidden-west'},
    ],
    '恐怖': [
        {'title': '生化危机4 重制版', 'score': '10/10', 'genres': ['恐怖', '动作', '生存'], 'description': '经典恐怖游戏的完美重制，紧张刺激的战斗和谜题。', 'release_date': '2023年3月24日', 'url': 'https://www.ign.com/games/resident-evil-4-remake'},
        {'title': '生化危机2 重制版', 'score': '9/10', 'genres': ['恐怖', '生存', '动作'], 'description': '浣熊市噩梦的完美重现，里昂和克莱尔的经典故事。', 'release_date': '2019年1月25日', 'url': 'https://www.ign.com/games/resident-evil-2'},
        {'title': '死亡空间 重制版', 'score': '9/10', 'genres': ['恐怖', '生存', '第三人称射击'], 'description': '石村号上的深空恐惧，视觉和音效的完美升级。', 'release_date': '2023年1月27日', 'url': 'https://www.ign.com/games/dead-space'},
        {'title': '寂静岭2', 'score': '9/10', 'genres': ['恐怖', '生存', '心理恐怖'], 'description': '心理恐怖的巅峰之作，雾蒙蒙的小镇和令人不安的氛围。', 'release_date': '2001年9月24日', 'url': 'https://www.ign.com/games/silent-hill-2'},
        {'title': '逃生', 'score': '9/10', 'genres': ['恐怖', '生存', '第一人称'], 'description': '最纯粹的恐怖体验，手持摄像机的无助逃生之旅。', 'release_date': '2013年9月4日', 'url': 'https://www.ign.com/games/outlast'},
        {'title': '恶灵附身', 'score': '8.5/10', 'genres': ['恐怖', '生存', '动作'], 'description': '三上真司的原创恐怖，扭曲的世界和精彩的Boss战。', 'release_date': '2014年10月14日', 'url': 'https://www.ign.com/games/the-evil-within'},
        {'title': 'Layers of Fear', 'score': '8.8/10', 'genres': ['恐怖', '心理恐怖', '解谜'], 'description': '画家的疯狂世界，不断变化的房间和心理恐惧。', 'release_date': '2016年2月16日', 'url': 'https://www.ign.com/games/layers-of-fear'},
        {'title': '直到黎明', 'score': '8.5/10', 'genres': ['恐怖', '互动电影', '生存'], 'description': '选择决定生死的恐怖互动电影，蝴蝶效应的完美体现。', 'release_date': '2015年8月25日', 'url': 'https://www.ign.com/games/until-dawn'},
        {'title': '血源诅咒', 'score': '9/10', 'genres': ['动作', '角色扮演', '恐怖'], 'description': '维多利亚哥特风格的动作RPG，克苏鲁式的恐惧。', 'release_date': '2015年3月24日', 'url': 'https://www.ign.com/games/bloodborne'},
        {'title': '控制', 'score': '9/10', 'genres': ['动作', '冒险', '超自然'], 'description': 'Remedy的超自然冒险，神秘的联邦控制局和精彩的超能力战斗。', 'release_date': '2019年8月27日', 'url': 'https://www.ign.com/games/control'},
    ],
    '策略': [
        {'title': '文明6', 'score': '9.5/10', 'genres': ['策略', '回合制', '模拟'], 'description': '席德·梅尔的文明系列巅峰，建立你的帝国直至太空时代。', 'release_date': '2016年10月21日', 'url': 'https://www.ign.com/games/sid-meiers-civilization-vi'},
        {'title': '王国风云3', 'score': '10/10', 'genres': ['策略', '模拟', '角色扮演'], 'description': 'Paradox的中世纪王朝模拟，联姻、阴谋、战争。', 'release_date': '2020年9月1日', 'url': 'https://www.ign.com/games/crusader-kings-iii'},
        {'title': '全面战争：战锤3', 'score': '9/10', 'genres': ['策略', '回合制', '即时战略'], 'description': '奇幻世界的全面战争，宏大的战役和精彩的单位设计。', 'release_date': '2022年2月17日', 'url': 'https://www.ign.com/games/total-war-warhammer-iii'},
        {'title': '英雄连2', 'score': '9/10', 'genres': ['策略', '即时战略', '二战'], 'description': '二战东线的残酷战斗，精彩的单人战役和多人对战。', 'release_date': '2013年6月25日', 'url': 'https://www.ign.com/games/company-of-heroes-2'},
        {'title': '星际争霸2', 'score': '9.5/10', 'genres': ['策略', '即时战略', '科幻'], 'description': '暴雪的RTS神作，三族平衡和精彩的电竞比赛。', 'release_date': '2010年7月27日', 'url': 'https://www.ign.com/games/starcraft-ii-wings-of-liberty'},
        {'title': 'XCOM2', 'score': '9.5/10', 'genres': ['策略', '回合制', '战术'], 'description': '外星人统治下的地球抵抗，紧张的战术战斗和基地管理。', 'release_date': '2016年2月5日', 'url': 'https://www.ign.com/games/xcom-2'},
        {'title': '战争机器：战术', 'score': '8.5/10', 'genres': ['策略', '回合制', '战术'], 'description': '回合制的战争机器体验，精彩的战术和角色系统。', 'release_date': '2020年4月28日', 'url': 'https://www.ign.com/games/gears-tactics'},
        {'title': '火焰纹章：风花雪月', 'score': '9/10', 'genres': ['策略', '回合制', '角色扮演'], 'description': '学院生活与战场策略的完美结合，多周目的精彩故事。', 'release_date': '2019年7月26日', 'url': 'https://www.ign.com/games/fire-emblem-three-houses'},
        {'title': '高级战争1+2', 'score': '9/10', 'genres': ['策略', '回合制', '战术'], 'description': '任天堂经典回合制策略游戏的完美重制。', 'release_date': '2023年4月21日', 'url': 'https://www.ign.com/games/advance-wars-1-plus-2-re-boot-camp'},
        {'title': '王国风云2', 'score': '9/10', 'genres': ['策略', '模拟', '角色扮演'], 'description': 'Paradox的经典中世纪策略游戏，你的王朝由你书写。', 'release_date': '2012年2月14日', 'url': 'https://www.ign.com/games/crusader-kings-ii'},
    ],
    '射击': [
        {'title': '半条命：爱莉克斯', 'score': '10/10', 'genres': ['射击', '第一人称', 'VR', '动作'], 'description': 'VR游戏的里程碑，半条命系列的精彩回归。', 'release_date': '2020年3月23日', 'url': 'https://www.ign.com/games/half-life-alyx'},
        {'title': '毁灭战士：永恒', 'score': '9/10', 'genres': ['射击', '第一人称', '动作'], 'description': '最纯粹的FPS爽快感，高速移动和暴力美学。', 'release_date': '2020年3月20日', 'url': 'https://www.ign.com/games/doom-eternal'},
        {'title': '无主之地3', 'score': '9/10', 'genres': ['射击', '第一人称', '角色扮演', '合作'], 'description': '潘多拉星球的疯狂冒险，海量武器和搞笑剧情。', 'release_date': '2019年9月13日', 'url': 'https://www.ign.com/games/borderlands-3'},
        {'title': '德军总部2：新巨像', 'score': '9.5/10', 'genres': ['射击', '第一人称', '动作'], 'description': 'BJ Blazkowicz的美国革命，精彩的故事和爽快的射击。', 'release_date': '2017年10月27日', 'url': 'https://www.ign.com/games/wolfenstein-ii-the-new-colossus'},
        {'title': '孤岛惊魂5', 'score': '8.9/10', 'genres': ['射击', '第一人称', '开放世界'], 'description': '蒙大拿州的邪教危机，精彩的开放世界和合作模式。', 'release_date': '2018年3月27日', 'url': 'https://www.ign.com/games/far-cry-5'},
        {'title': '泰坦陨落2', 'score': '9/10', 'genres': ['射击', '第一人称', '动作'], 'description': '最被低估的FPS神作，精彩的单人战役和流畅的移动。', 'release_date': '2016年10月28日', 'url': 'https://www.ign.com/games/titanfall-2'},
        {'title': 'CS2', 'score': '9/10', 'genres': ['射击', '第一人称', '竞技', '多人'], 'description': '经典竞技FPS的续作，Source 2引擎带来的全新体验。', 'release_date': '2023年9月27日', 'url': 'https://www.ign.com/games/counter-strike-2'},
        {'title': '守望先锋2', 'score': '8/10', 'genres': ['射击', '第一人称', '团队', '竞技'], 'description': '5v5的英雄射击游戏，精彩的角色设计和团队配合。', 'release_date': '2022年10月4日', 'url': 'https://www.ign.com/games/overwatch-2'},
        {'title': '光环：无限', 'score': '9/10', 'genres': ['射击', '第一人称', '开放世界'], 'description': '士官长的最新冒险，精彩的开放世界和多人对战。', 'release_date': '2021年12月8日', 'url': 'https://www.ign.com/games/halo-infinite'},
        {'title': '死亡循环', 'score': '9/10', 'genres': ['射击', '第一人称', '动作', '时间循环'], 'description': 'Arkane的时间循环射击，精彩的关卡设计和多种解法。', 'release_date': '2021年9月14日', 'url': 'https://www.ign.com/games/deathloop'},
    ],
    '休闲': [
        {'title': '星露谷物语', 'score': '9.5/10', 'genres': ['模拟', '休闲', '角色扮演', '农场'], 'description': '最治愈的农场生活游戏，种田、钓鱼、恋爱、挖矿。', 'release_date': '2016年2月26日', 'url': 'https://www.ign.com/games/stardew-valley'},
        {'title': '动物森友会', 'score': '9/10', 'genres': ['模拟', '休闲', '生活', '社交'], 'description': '无人岛的悠闲生活，创造属于你的梦幻岛屿。', 'release_date': '2020年3月20日', 'url': 'https://www.ign.com/games/animal-crossing-new-horizons'},
        {'title': '模拟人生4', 'score': '9/10', 'genres': ['模拟', '休闲', '生活'], 'description': 'EA的经典生活模拟，创造你的模拟人并引导他们的人生。', 'release_date': '2014年9月2日', 'url': 'https://www.ign.com/games/the-sims-4'},
        {'title': '我的世界', 'score': '10/10', 'genres': ['沙盒', '休闲', '生存', '创造'], 'description': '最伟大的沙盒游戏，无限的创造力和无限的可能。', 'release_date': '2011年11月18日', 'url': 'https://www.ign.com/games/minecraft'},
        {'title': '泰拉瑞亚', 'score': '9/10', 'genres': ['沙盒', '动作', '冒险', '生存'], 'description': '2D沙盒的神作，探索、战斗、建造、收集。', 'release_date': '2011年5月16日', 'url': 'https://www.ign.com/games/terraria'},
        {'title': '糖豆人', 'score': '8.5/10', 'genres': ['休闲', '派对', '竞技', '大逃杀'], 'description': '欢乐的派对游戏，淘汰赛制的搞笑闯关。', 'release_date': '2020年8月4日', 'url': 'https://www.ign.com/games/fall-guys-ultimate-knockout'},
        {'title': 'Among Us', 'score': '9/10', 'genres': ['休闲', '派对', '社交推理'], 'description': '太空狼人杀，找出隐藏的内鬼或伪装到底。', 'release_date': '2018年6月15日', 'url': 'https://www.ign.com/games/among-us'},
        {'title': '胡闹厨房2', 'score': '9/10', 'genres': ['休闲', '合作', '派对'], 'description': '分手厨房的续作，在混乱的厨房中合作完成订单。', 'release_date': '2018年8月7日', 'url': 'https://www.ign.com/games/overcooked-2'},
        {'title': '双人成行', 'score': '10/10', 'genres': ['动作', '冒险', '合作', '解谜'], 'description': '必须双人合作的精彩冒险，每个关卡都有新玩法。', 'release_date': '2021年3月26日', 'url': 'https://www.ign.com/games/it-takes-two'},
        {'title': '植物大战僵尸', 'score': '9/10', 'genres': ['休闲', '塔防', '策略'], 'description': '经典塔防游戏，用植物保卫你的花园。', 'release_date': '2009年5月5日', 'url': 'https://www.ign.com/games/plants-vs-zombies'},
    ],
    '模拟': [
        {'title': '城市：天际线', 'score': '9/10', 'genres': ['模拟', '建造', '经营', '城市'], 'description': '最好的城市建造游戏，规划你的梦想都市。', 'release_date': '2015年3月10日', 'url': 'https://www.ign.com/games/cities-skylines'},
        {'title': '冰汽时代', 'score': '9/10', 'genres': ['模拟', '策略', '生存', '建造'], 'description': '末日冰封世界中的社会生存模拟，道德与生存的抉择。', 'release_date': '2018年4月24日', 'url': 'https://www.ign.com/games/frostpunk'},
        {'title': '火星求生', 'score': '8.5/10', 'genres': ['模拟', '策略', '建造', '科幻'], 'description': '在红色星球建立人类殖民地，管理资源和探索。', 'release_date': '2018年3月15日', 'url': 'https://www.ign.com/games/surviving-mars'},
        {'title': '过山车之星', 'score': '9/10', 'genres': ['模拟', '建造', '经营'], 'description': '建造你梦想中的主题公园，设计刺激的过山车。', 'release_date': '2016年11月17日', 'url': 'https://www.ign.com/games/planet-coaster'},
        {'title': '动物园之星', 'score': '9/10', 'genres': ['模拟', '建造', '经营'], 'description': '建造野生动物乐园，照顾可爱的动物们。', 'release_date': '2019年11月5日', 'url': 'https://www.ign.com/games/planet-zoo'},
        {'title': '双点医院', 'score': '8.5/10', 'genres': ['模拟', '经营', '策略', '幽默'], 'description': '主题医院的精神续作，经营搞笑的疯狂医院。', 'release_date': '2018年8月30日', 'url': 'https://www.ign.com/games/two-point-hospital'},
        {'title': '纪元1800', 'score': '9/10', 'genres': ['模拟', '策略', '建造', '历史'], 'description': '工业革命时代的城市建造，贸易、外交、探索。', 'release_date': '2019年4月16日', 'url': 'https://www.ign.com/games/anno-1800'},
        {'title': '监狱建筑师', 'score': '9/10', 'genres': ['模拟', '策略', '建造', '管理'], 'description': '设计并经营你的监狱，管理囚犯和安全。', 'release_date': '2015年10月6日', 'url': 'https://www.ign.com/games/prison-architect'},
        {'title': '边缘世界', 'score': '9/10', 'genres': ['模拟', '策略', '生存', '建造'], 'description': '在外星球建立殖民地，管理殖民者的生活和情绪。', 'release_date': '2018年10月17日', 'url': 'https://www.ign.com/games/rimworld'},
        {'title': '工人物语', 'score': '8.5/10', 'genres': ['模拟', '策略', '建造', '经济'], 'description': '经典的经济模拟游戏，建立繁荣的中世纪王国。', 'release_date': '1993年12月17日', 'url': 'https://www.ign.com/games/the-settlers'},
    ],
    '多人': [
        {'title': '英雄联盟', 'score': '9.5/10', 'genres': ['MOBA', '策略', '动作', '竞技', '多人'], 'description': '最流行的MOBA游戏，精彩的5v5团队对战。', 'release_date': '2009年10月27日', 'url': 'https://www.ign.com/games/league-of-legends'},
        {'title': 'DOTA2', 'score': '9/10', 'genres': ['MOBA', '策略', '动作', '竞技', '多人'], 'description': '最深度的MOBA游戏，精确的平衡和精彩的国际赛事。', 'release_date': '2013年7月9日', 'url': 'https://www.ign.com/games/dota-2'},
        {'title': 'CS2', 'score': '9/10', 'genres': ['射击', '第一人称', '竞技', '多人'], 'description': '经典竞技FPS的续作，5v5的紧张战术对抗。', 'release_date': '2023年9月27日', 'url': 'https://www.ign.com/games/counter-strike-2'},
        {'title': 'Apex英雄', 'score': '9/10', 'genres': ['射击', '第一人称', '大逃杀', '多人'], 'description': '最流畅的大逃杀游戏，英雄技能和团队配合。', 'release_date': '2019年2月4日', 'url': 'https://www.ign.com/games/apex-legends'},
        {'title': 'Valorant', 'score': '9/10', 'genres': ['射击', '第一人称', '战术', '竞技', '多人'], 'description': '拳头游戏的5v5战术射击，角色技能与精准射击结合。', 'release_date': '2020年6月2日', 'url': 'https://www.ign.com/games/valorant'},
        {'title': '魔兽世界', 'score': '9.5/10', 'genres': ['MMORPG', '角色扮演', '多人'], 'description': '最伟大的MMORPG，艾泽拉斯的史诗冒险。', 'release_date': '2004年11月23日', 'url': 'https://www.ign.com/games/world-of-warcraft'},
        {'title': '最终幻想14', 'score': '9.5/10', 'genres': ['MMORPG', '角色扮演', '多人'], 'description': '最成功的日式MMORPG，精彩的主线故事。', 'release_date': '2013年8月27日', 'url': 'https://www.ign.com/games/final-fantasy-xiv-a-realm-reborn'},
        {'title': '怪物猎人：世界', 'score': '9/10', 'genres': ['动作', '角色扮演', '合作', '多人'], 'description': '狩猎巨大怪物，收集素材，打造装备。', 'release_date': '2018年1月26日', 'url': 'https://www.ign.com/games/monster-hunter-world'},
        {'title': '艾尔登法环', 'score': '10/10', 'genres': ['动作', '角色扮演', '开放世界', '合作'], 'description': '可以联机合作的魂系开放世界，共同挑战Boss。', 'release_date': '2022年2月25日', 'url': 'https://www.ign.com/games/elden-ring'},
        {'title': '使命召唤：现代战争3', 'score': '8.5/10', 'genres': ['射击', '第一人称', '竞技', '多人'], 'description': '经典FPS系列的最新作，精彩的多人对战。', 'release_date': '2023年11月10日', 'url': 'https://www.ign.com/games/call-of-duty-modern-warfare-iii'},
    ],
}

GENRE_MAPPING = {
    '动作': '动作',
    'act': '动作',
    'action': '动作',
    '战斗': '动作',
    '打击': '动作',
    '格斗': '动作',
    '冒险': '冒险',
    'adventure': '冒险',
    '探险': '冒险',
    '探索': '冒险',
    '角色扮演': '角色扮演',
    'rpg': '角色扮演',
    'role': '角色扮演',
    '养成': '角色扮演',
    '幻想': '角色扮演',
    '开放世界': '开放世界',
    '沙盒': '开放世界',
    '自由': '开放世界',
    '恐怖': '恐怖',
    '惊悚': '恐怖',
    '生存': '恐怖',
    '策略': '策略',
    '战棋': '策略',
    '战略': '策略',
    '战术': '策略',
    '塔防': '策略',
    '回合制': '策略',
    '射击': '射击',
    'shooter': '射击',
    'fps': '射击',
    'tps': '射击',
    '枪战': '射击',
    '第一人称': '射击',
    '休闲': '休闲',
    'casual': '休闲',
    '放松': '休闲',
    '轻松': '休闲',
    '放置': '休闲',
    'idle': '休闲',
    '模拟': '模拟',
    'sim': '模拟',
    '经营': '模拟',
    '建造': '模拟',
    '农场': '模拟',
    '生活': '模拟',
    '多人': '多人',
    'multiplayer': '多人',
    '联机': '多人',
    '合作': '多人',
    'coop': '多人',
    '对战': '多人',
    '竞技': '多人',
    '组队': '多人',
    '朋友': '多人',
    '单人': '冒险',
    '单机': '冒险',
    '独立游戏': '冒险',
    'indie': '冒险',
    '卡牌': '策略',
    '体育': '休闲',
    '竞速': '动作',
    '解谜': '冒险',
}

DEFAULT_GENRE = '动作'

class IgnCrawler(BaseCrawler):
    BASE_URL = "https://www.ign.com"
    GAMES_URL = f"{BASE_URL}/games"
    
    def __init__(self, timeout: int = 15):
        super().__init__(timeout=timeout)
        self.headers.update({
            'Referer': 'https://www.ign.com/',
        })
    
    def get_recent_games(self, count: int = 20) -> List[Dict[str, Any]]:
        games = []
        try:
            params = {
                'sort': 'date',
                'platform': 'all',
            }
            
            response = self._get(self.GAMES_URL, params=params)
            soup = self._parse_html(response.text)
            
            game_items = soup.select('.item-card')
            
            for item in game_items[:count]:
                try:
                    game = self._parse_game_item(item)
                    if game:
                        games.append(game)
                except Exception as e:
                    logger.warning(f"Error parsing IGN game item: {e}")
                    continue
            
            logger.info(f"Successfully crawled {len(games)} games from IGN")
            return games
            
        except Exception as e:
            logger.error(f"Error crawling IGN: {e}")
            return self._get_sample_games()
    
    def _parse_game_item(self, item) -> Dict[str, Any]:
        title_elem = item.select_one('.item-title a') or item.select_one('h3 a')
        title = self._clean_text(title_elem.text) if title_elem else '未知游戏'
        
        url = ''
        if title_elem:
            href = title_elem.get('href', '')
            if href.startswith('http'):
                url = href
            else:
                url = f"{self.BASE_URL}{href}"
        
        score_elem = item.select_one('.score') or item.select_one('.review-score')
        score = self._clean_text(score_elem.text) if score_elem else ''
        
        image_elem = item.select_one('img')
        image_url = image_elem.get('src', '') if image_elem else ''
        
        genres = []
        genre_elems = item.select('.genre') or item.select('.tag')
        for elem in genre_elems:
            genre = self._clean_text(elem.text)
            if genre and genre not in ['Review', 'Preview', 'News']:
                genres.append(genre)
        
        description = ''
        desc_elem = item.select_one('.description') or item.select_one('.item-description')
        if desc_elem:
            description = self._clean_text(desc_elem.text)
        
        date_elem = item.select_one('.date') or item.select_one('.publish-date')
        release_date = self._clean_text(date_elem.text) if date_elem else ''
        
        return {
            'title': title,
            'url': url,
            'score': score,
            'image_url': image_url,
            'genres': genres,
            'description': description,
            'release_date': release_date,
            'price': 'N/A',
            'source': 'IGN',
            'crawled_at': datetime.now().isoformat()
        }
    
    def _get_sample_games(self) -> List[Dict[str, Any]]:
        return [
            {
                'title': '赛博朋克2077',
                'url': 'https://www.ign.com/games/cyberpunk-2077',
                'score': '9/10',
                'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/1091500/header.jpg',
                'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/1091500/capsule_616x353.jpg',
                'app_id': '1091500',
                'genres': ['角色扮演', '开放世界', '动作'],
                'description': '赛博朋克2077是一款开放世界动作角色扮演游戏，设定在未来都市夜之城。',
                'release_date': '2020年12月10日',
                'price': 'N/A',
                'source': 'IGN',
                'crawled_at': datetime.now().isoformat()
            },
            {
                'title': '霍格沃茨之遗',
                'url': 'https://www.ign.com/games/hogwarts-legacy',
                'score': '9/10',
                'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/990080/header.jpg',
                'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/990080/capsule_616x353.jpg',
                'app_id': '990080',
                'genres': ['动作', '冒险', '角色扮演'],
                'description': '霍格沃茨之遗是一款沉浸式开放世界动作角色扮演游戏，设定在哈利波特的魔法世界中。',
                'release_date': '2023年2月10日',
                'price': 'N/A',
                'source': 'IGN',
                'crawled_at': datetime.now().isoformat()
            }
        ]
    
    def get_top_classic_games(self, genres: List[str] = None, count: int = 10) -> List[Dict[str, Any]]:
        target_genres = self._map_genres(genres) if genres else [DEFAULT_GENRE]
        
        all_matching_games = []
        seen_titles = set()
        
        for target_genre in target_genres:
            games = IGN_TOP_GAMES.get(target_genre, [])
            for game in games:
                if game['title'] not in seen_titles:
                    seen_titles.add(game['title'])
                    game_with_metadata = {
                        'title': game['title'],
                        'url': game['url'],
                        'score': game['score'],
                        'image_url': '',
                        'capsule_image': '',
                        'app_id': '',
                        'genres': game['genres'],
                        'description': game['description'],
                        'release_date': game['release_date'],
                        'price': 'N/A',
                        'source': 'IGN经典',
                        'is_classic': True,
                        'ign_score': self._parse_ign_score(game['score']),
                        'crawled_at': datetime.now().isoformat()
                    }
                    all_matching_games.append(game_with_metadata)
        
        all_matching_games.sort(key=lambda x: x.get('ign_score', 0), reverse=True)
        
        result = all_matching_games[:count]
        
        logger.info(f"Found {len(result)} classic IGN games for genres: {target_genres}")
        return result
    
    def _map_genres(self, input_genres: List[str]) -> List[str]:
        mapped = set()
        for genre in input_genres:
            genre_lower = genre.lower()
            if genre_lower in GENRE_MAPPING:
                mapped.add(GENRE_MAPPING[genre_lower])
            else:
                for key, value in GENRE_MAPPING.items():
                    if key in genre_lower or genre_lower in key:
                        mapped.add(value)
                        break
        
        if not mapped:
            mapped.add(DEFAULT_GENRE)
        
        return list(mapped)
    
    def _parse_ign_score(self, score_str: str) -> float:
        try:
            if '/' in score_str:
                parts = score_str.split('/')
                if len(parts) == 2:
                    return float(parts[0].strip())
            return float(score_str.strip())
        except (ValueError, AttributeError):
            return 0.0
    
    def search_games(self, query: str = '', count: int = 20) -> List[Dict[str, Any]]:
        if query:
            genres = [query]
            classic_games = self.get_top_classic_games(genres, count // 2)
        else:
            classic_games = self.get_top_classic_games(count=count // 2)
        
        recent_games = self.get_recent_games(count // 2)
        
        combined = classic_games + recent_games
        return combined[:count]
