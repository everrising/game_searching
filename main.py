from app import app, steam_crawler, ign_crawler, game_graph
import settings
import logging

logger = logging.getLogger(__name__)

def init_game_graph():
    logger.info("Initializing game graph with sample games...")
    
    games = []
    
    sample_games = [
        {
            'title': '艾尔登法环',
            'app_id': '1245620',
            'url': 'https://store.steampowered.com/app/1245620/Elden_Ring/',
            'release_date': '2022年2月25日',
            'price': '¥298',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/1245620/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/1245620/capsule_616x353.jpg',
            'genres': ['动作', '角色扮演', '开放世界', '魂系'],
            'description': '艾尔登法环是一款动作角色扮演游戏，由FromSoftware开发，万代南梦宫娱乐发行。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '9.5/10'
        },
        {
            'title': '博德之门3',
            'app_id': '1086940',
            'url': 'https://store.steampowered.com/app/1086940/Baldurs_Gate_3/',
            'release_date': '2023年8月3日',
            'price': '¥298',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/1086940/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/1086940/capsule_616x353.jpg',
            'genres': ['角色扮演', '回合制', '奇幻', 'D&D'],
            'description': '博德之门3是一款基于龙与地下城规则的角色扮演游戏。',
            'review': '好评如潮',
            'source': 'Steam',
            'score': '10/10'
        },
        {
            'title': '赛博朋克2077',
            'app_id': '1091500',
            'url': 'https://store.steampowered.com/app/1091500/Cyberpunk_2077/',
            'release_date': '2020年12月10日',
            'price': '¥280',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/1091500/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/1091500/capsule_616x353.jpg',
            'genres': ['角色扮演', '开放世界', '动作', '科幻', 'FPS'],
            'description': '赛博朋克2077是一款开放世界动作角色扮演游戏，设定在未来都市夜之城。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '9/10'
        },
        {
            'title': '霍格沃茨之遗',
            'app_id': '990080',
            'url': 'https://store.steampowered.com/app/990080/Hogwarts_Legacy/',
            'release_date': '2023年2月10日',
            'price': '¥199',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/990080/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/990080/capsule_616x353.jpg',
            'genres': ['动作', '冒险', '角色扮演', '奇幻', '开放世界'],
            'description': '霍格沃茨之遗是一款沉浸式开放世界动作角色扮演游戏，设定在哈利波特的魔法世界中。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '9/10'
        },
        {
            'title': '只狼：影逝二度',
            'app_id': '814380',
            'url': 'https://store.steampowered.com/app/814380/Sekiro_Shadows_Die_Twice/',
            'release_date': '2019年3月22日',
            'price': '¥268',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/814380/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/814380/capsule_616x353.jpg',
            'genres': ['动作', '冒险', '魂系', '武士', '历史'],
            'description': '只狼：影逝二度是一款由FromSoftware开发的动作冒险游戏。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '9/10'
        },
        {
            'title': '黑暗之魂3',
            'app_id': '374320',
            'url': 'https://store.steampowered.com/app/374320/DARK_SOULS_III/',
            'release_date': '2016年4月12日',
            'price': '¥268',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/374320/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/374320/capsule_616x353.jpg',
            'genres': ['动作', '角色扮演', '魂系', '困难', '奇幻'],
            'description': '黑暗之魂3是一款动作角色扮演游戏，是黑暗之魂系列的最终章。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '9/10'
        },
        {
            'title': 'GTA5',
            'app_id': '271590',
            'url': 'https://store.steampowered.com/app/271590/Grand_Theft_Auto_V/',
            'release_date': '2015年4月14日',
            'price': '¥148',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/271590/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/271590/capsule_616x353.jpg',
            'genres': ['动作', '冒险', '开放世界', '犯罪', '第三人称', '多人'],
            'description': 'GTA5是一款开放世界动作冒险游戏，设定在虚构的洛圣都。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '9/10'
        },
        {
            'title': '巫师3：狂猎',
            'app_id': '292030',
            'url': 'https://store.steampowered.com/app/292030/The_Witcher_3_Wild_Hunt/',
            'release_date': '2015年5月19日',
            'price': '¥127',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/292030/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/292030/capsule_616x353.jpg',
            'genres': ['角色扮演', '开放世界', '动作', '奇幻', '剧情'],
            'description': '巫师3：狂猎是一款开放世界角色扮演游戏，玩家扮演职业怪物杀手杰洛特。',
            'review': '好评如潮',
            'source': 'Steam',
            'score': '10/10'
        },
        {
            'title': '上古卷轴5：天际',
            'app_id': '489830',
            'url': 'https://store.steampowered.com/app/489830/The_Elder_Scrolls_V_Skyrim/',
            'release_date': '2016年10月28日',
            'price': '¥129',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/489830/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/489830/capsule_616x353.jpg',
            'genres': ['角色扮演', '开放世界', '奇幻', '模组', '第一人称'],
            'description': '上古卷轴5：天际是一款开放世界角色扮演游戏，设定在泰姆瑞尔大陆。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '9.5/10'
        },
        {
            'title': '生化危机4：重制版',
            'app_id': '2050650',
            'url': 'https://store.steampowered.com/app/2050650/Resident_Evil_4/',
            'release_date': '2023年3月24日',
            'price': '¥328',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/2050650/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/2050650/capsule_616x353.jpg',
            'genres': ['动作', '冒险', '恐怖', '生存', '射击', '第三人称'],
            'description': '生化危机4：重制版是卡普空经典游戏的重制版本。',
            'review': '好评如潮',
            'source': 'Steam',
            'score': '9.5/10'
        },
        {
            'title': '星穹铁道',
            'app_id': '2267100',
            'url': 'https://store.steampowered.com/app/2267100/Honkai_Star_Rail/',
            'release_date': '2023年4月26日',
            'price': '免费',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/2267100/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/2267100/capsule_616x353.jpg',
            'genres': ['角色扮演', '回合制', '策略', '免费', '二次元'],
            'description': '星穹铁道是一款回合制角色扮演游戏，由米哈游开发。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '8.5/10'
        },
        {
            'title': '原神',
            'app_id': '1599520',
            'url': 'https://store.steampowered.com/app/1599520/Genshin_Impact/',
            'release_date': '2020年9月28日',
            'price': '免费',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/1599520/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/1599520/capsule_616x353.jpg',
            'genres': ['角色扮演', '开放世界', '动作', '免费', '二次元', '冒险'],
            'description': '原神是一款开放世界动作角色扮演游戏，由米哈游开发。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '8/10'
        },
        {
            'title': '文明6',
            'app_id': '289070',
            'url': 'https://store.steampowered.com/app/289070/Sid_Meiers_Civilization_VI/',
            'release_date': '2016年10月21日',
            'price': '¥199',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/289070/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/289070/capsule_616x353.jpg',
            'genres': ['策略', '回合制', '历史', '模拟', '4X'],
            'description': '文明6是一款回合制策略游戏，玩家需要建立一个从石器时代发展到信息时代的帝国。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '8.5/10'
        },
        {
            'title': '饥荒',
            'app_id': '219740',
            'url': 'https://store.steampowered.com/app/219740/Dont_Starve/',
            'release_date': '2013年4月23日',
            'price': '¥24',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/219740/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/219740/capsule_616x353.jpg',
            'genres': ['生存', '独立', '冒险', '合作', '多人'],
            'description': '饥荒是一款生存冒险游戏，玩家需要在一个充满怪物的世界中生存。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '9/10'
        },
        {
            'title': '星露谷物语',
            'app_id': '413150',
            'url': 'https://store.steampowered.com/app/413150/Stardew_Valley/',
            'release_date': '2016年2月26日',
            'price': '¥48',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/413150/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/413150/capsule_616x353.jpg',
            'genres': ['模拟', '经营', '农场', '休闲', '独立', '角色扮演'],
            'description': '星露谷物语是一款农场模拟经营游戏，玩家继承了祖父的农场。',
            'review': '好评如潮',
            'source': 'Steam',
            'score': '9.5/10'
        },
        {
            'title': '泰拉瑞亚',
            'app_id': '105600',
            'url': 'https://store.steampowered.com/app/105600/Terraria/',
            'release_date': '2011年5月16日',
            'price': '¥36',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/105600/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/105600/capsule_616x353.jpg',
            'genres': ['沙盒', '开放世界', '生存', '动作', '冒险', '独立'],
            'description': '泰拉瑞亚是一款2D沙盒游戏，玩家可以探索、建造和战斗。',
            'review': '好评如潮',
            'source': 'Steam',
            'score': '10/10'
        },
        {
            'title': '我的世界',
            'app_id': '',
            'url': 'https://www.minecraft.net/',
            'release_date': '2011年11月18日',
            'price': '¥89',
            'image_url': '',
            'capsule_image': '',
            'genres': ['沙盒', '开放世界', '生存', '创造', '建造', '多人'],
            'description': '我的世界是一款沙盒游戏，玩家可以在一个由方块组成的世界中建造和探索。',
            'review': '特别好评',
            'source': 'Mojang',
            'score': '9.5/10'
        },
        {
            'title': 'CS2',
            'app_id': '730',
            'url': 'https://store.steampowered.com/app/730/CounterStrike_2/',
            'release_date': '2023年9月27日',
            'price': '免费',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/730/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/730/capsule_616x353.jpg',
            'genres': ['射击', 'FPS', '竞技', '多人', '战术', '免费'],
            'description': 'CS2是一款团队战术射击游戏，反恐精英与恐怖分子之间的对抗。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '8/10'
        },
        {
            'title': 'DOTA2',
            'app_id': '570',
            'url': 'https://store.steampowered.com/app/570/Dota_2/',
            'release_date': '2013年7月9日',
            'price': '免费',
            'image_url': 'https://cdn.akamai.steamstatic.com/steam/apps/570/header.jpg',
            'capsule_image': 'https://cdn.akamai.steamstatic.com/steam/apps/570/capsule_616x353.jpg',
            'genres': ['MOBA', '策略', '动作', '竞技', '多人', '免费'],
            'description': 'DOTA2是一款多人在线战术竞技游戏。',
            'review': '特别好评',
            'source': 'Steam',
            'score': '9/10'
        },
        {
            'title': '英雄联盟',
            'app_id': '',
            'url': 'https://www.leagueoflegends.com/',
            'release_date': '2009年10月27日',
            'price': '免费',
            'image_url': '',
            'capsule_image': '',
            'genres': ['MOBA', '策略', '动作', '竞技', '多人', '免费'],
            'description': '英雄联盟是一款多人在线战术竞技游戏。',
            'review': '特别好评',
            'source': 'Riot Games',
            'score': '9/10'
        }
    ]
    
    games.extend(sample_games)
    
    added_count = game_graph.add_games(games)
    logger.info(f"Initialized graph with {added_count} sample games.")
    
    graph_data = game_graph.get_graph_data()
    logger.info(f"Graph stats: {graph_data.get('stats', {})}")

if __name__ == '__main__':
    init_game_graph()
    app.run(debug=True, host='0.0.0.0', port=settings.PORT)
