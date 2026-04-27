# 游戏搜索推荐系统

基于Python的智能游戏推荐系统，从Steam、IGN等平台获取最新游戏信息，提供个性化推荐和详细游戏信息。

## 功能特性

- 🎮 **多平台爬取**：Steam、IGN游戏数据获取
- 🤖 **AI智能推荐**：大模型生成个性化游戏描述
- 🎯 **详细信息弹窗**：点击游戏名称查看发行商、购买链接、评测链接等
- 🏷️ **类型筛选**：支持多种游戏类型选择
- 📊 **数据统计**：实时显示各平台游戏数量

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API

```bash
copy .env.example .env
```

编辑 `.env`：

```bash
MODEL_PROVIDER=deepseek
API_KEY=your-api-key-here
MODEL_NAME=deepseek-chat
```

支持的模型提供商：`deepseek`、`openai`、`qianwen`、`mock`（测试用）

### 3. 启动服务

```bash
python main.py
```

访问 http://localhost:5000

## 使用方式

1. 输入关键词（如"开放世界"、"角色扮演"）
2. 选择游戏类型（可多选）
3. 点击"获取推荐"
4. **点击游戏名称**查看详细信息（发行商、购买链接、评测等）

## 新功能：游戏详情弹窗

点击推荐列表中的**游戏名称**，弹出详细信息窗口：

| 信息类型 | 说明 |
|---------|------|
| 发行商/开发商 | 显示发行商和开发商名称，带官网链接 |
| 购买链接 | Steam等平台的购买链接，显示当前价格 |
| 专家评测 | IGN、Gamespot、Metacritic评测链接 |
| 详细标签 | Steam商店的详细游戏标签 |
| 支持语言 | 游戏支持的语言列表 |
| 系统需求 | 最低配置要求 |

## 配置说明

| 环境变量 | 说明 | 默认值 |
|---------|------|--------|
| `MODEL_PROVIDER` | AI模型提供商 | `mock` |
| `API_KEY` | API密钥 | 无 |
| `MODEL_NAME` | 模型名称 | 各提供商默认 |
| `MAX_RECOMMENDATIONS` | 最大推荐数 | `5` |
| `FLASK_DEBUG` | 调试模式 | `true` |

## 项目结构

```
game_searching/
├── app.py                 # Flask应用
├── main.py                # 启动脚本
├── requirements.txt       # 依赖
├── .env.example          # 环境变量示例
├── crawlers/             # 爬虫模块
│   ├── steam_crawler.py
│   ├── ign_crawler.py
│   └── game_detail_crawler.py  # 游戏详情爬虫
├── llm/                  # AI模型模块
├── templates/            # 前端页面
└── utils/                # 工具函数
```

## API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/games/recommend` | POST | 获取游戏推荐 |
| `/api/games/detail` | POST | 获取游戏详细信息 |
| `/api/games/<app_id>/detail` | GET | 获取Steam游戏详情 |
| `/api/health` | GET | 健康检查 |

## 注意事项

- 遵守各平台使用条款，合理设置请求频率
- 真实AI API会产生费用，请合理控制调用量
- 生产环境请禁用调试模式

## 许可证

MIT License
