# 游戏搜索推荐系统

一个基于Python的智能游戏推荐系统，能够从Steam、IGN等主流游戏平台爬取最新游戏信息，并根据用户偏好提供个性化推荐。

## 功能特性

- 🎮 **多平台游戏爬取**：支持从Steam、IGN等平台获取最新游戏信息
- 🤖 **AI智能推荐**：基于大模型API生成个性化游戏推荐和描述
- 🌐 **Web界面**：美观的Web前端，支持关键词搜索和类型筛选
- 📊 **实时数据**：动态获取最新发行的游戏信息
- 🔧 **可扩展性**：模块化设计，易于添加新的游戏平台和AI模型

## 项目结构

```
game_searching/
├── app.py                  # Flask应用主入口
├── main.py                 # 启动脚本
├── requirements.txt        # Python依赖
├── .env.example           # 环境变量示例
├── README.md              # 项目文档
├── crawlers/              # 爬虫模块
│   ├── __init__.py
│   ├── base_crawler.py    # 爬虫基类
│   ├── steam_crawler.py   # Steam爬虫
│   └── ign_crawler.py     # IGN爬虫
├── llm/                   # 大模型模块
│   ├── __init__.py
│   └── generator.py       # AI描述生成器
├── utils/                 # 工具模块
│   ├── __init__.py
│   └── config.py          # 配置管理
└── templates/             # 前端模板
    └── index.html         # 主页面
```

## 安装步骤

1. **克隆项目**
```bash
cd d:\pythonproject\game_searching
```

2. **创建虚拟环境（推荐）**
```bash
python -m venv venv

# Windows激活虚拟环境
venv\Scripts\activate

# Linux/Mac激活虚拟环境
source venv/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置环境变量**
```bash
# 复制环境变量模板
copy .env.example .env

# 编辑.env文件，配置OpenAI API Key（可选）
OPENAI_API_KEY=your-api-key-here
LLM_PROVIDER=openai  # 或使用 mock 进行测试
```

## 快速开始

### 启动服务

```bash
python main.py
```

服务启动后，访问 http://localhost:5000 即可使用。

### 使用方式

1. **关键词搜索**：在输入框中输入感兴趣的游戏关键词（如"开放世界"、"像素风格"等）
2. **类型筛选**：点击游戏类型标签选择偏好的游戏类型
3. **获取推荐**：点击"获取推荐"按钮，系统将返回匹配的游戏并生成个性化描述

## API接口

### 获取近期游戏列表

```
GET /api/games/recent?source=all
```

参数：
- `source`: 数据源（可选值：`all`, `steam`, `ign`）

响应示例：
```json
{
    "success": true,
    "count": 10,
    "games": [
        {
            "title": "艾尔登法环",
            "app_id": "1245620",
            "url": "https://store.steampowered.com/app/1245620/",
            "release_date": "2022年2月25日",
            "price": "¥298",
            "genres": ["动作", "角色扮演"],
            "description": "...",
            "source": "Steam"
        }
    ]
}
```

### 获取游戏推荐

```
POST /api/games/recommend
Content-Type: application/json

{
    "input": "开放世界 冒险",
    "genres": ["动作", "角色扮演"]
}
```

响应示例：
```json
{
    "success": true,
    "count": 5,
    "recommendations": [
        {
            "game": {...},
            "description": "## 游戏标题\n\n这是一款..."
        }
    ]
}
```

## 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `LLM_PROVIDER` | AI模型提供商（`openai` 或 `mock`） | `mock` |
| `OPENAI_API_KEY` | OpenAI API密钥 | 无 |
| `OPENAI_MODEL` | 使用的OpenAI模型 | `gpt-3.5-turbo` |
| `CRAWLER_TIMEOUT` | 爬虫超时时间（秒） | 15 |
| `MAX_GAMES_PER_SOURCE` | 每个数据源最多爬取游戏数 | 20 |
| `MAX_RECOMMENDATIONS` | 最多返回推荐数 | 5 |

### AI模型配置

系统支持两种模式：

1. **Mock模式**（默认）：不调用真实API，使用预设模板生成描述。适合开发测试。
   
2. **OpenAI模式**：需要配置API Key，使用GPT模型生成高质量描述。

   ```bash
   # .env
   LLM_PROVIDER=openai
   OPENAI_API_KEY=sk-your-key-here
   ```

## 扩展开发

### 添加新的游戏平台

1. 在 `crawlers/` 目录下创建新的爬虫类，继承 `BaseCrawler`
2. 实现 `get_recent_games()` 方法
3. 在 `app.py` 中注册新的爬虫

示例：
```python
# crawlers/new_platform_crawler.py
from .base_crawler import BaseCrawler

class NewPlatformCrawler(BaseCrawler):
    def get_recent_games(self, count=20):
        # 实现爬取逻辑
        pass
```

### 添加新的AI模型

在 `llm/generator.py` 中添加新的 Provider 类，继承 `BaseLLMProvider`：

```python
class NewModelProvider(BaseLLMProvider):
    def generate(self, prompt, **kwargs):
        # 实现API调用逻辑
        pass
```

## 注意事项

1. **爬虫使用限制**：请遵守各平台的robots.txt规则和使用条款，合理设置请求频率
2. **API成本**：使用OpenAI API会产生费用，请合理控制调用量
3. **数据缓存**：生产环境建议添加数据缓存，减少重复爬取和API调用
4. **异常处理**：网络请求可能失败，系统已包含基本的异常处理和降级机制

## 故障排查

### 常见问题

1. **无法启动服务**
   - 检查Python版本（建议3.8+）
   - 确认依赖已正确安装

2. **爬虫无数据返回**
   - 检查网络连接
   - 可能是平台页面结构变更，需要更新爬虫逻辑
   - 系统会自动返回示例数据，不影响功能测试

3. **AI生成失败**
   - 检查API Key配置
   - 确认账户余额充足
   - 切换到mock模式进行测试

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！
