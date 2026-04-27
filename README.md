# 游戏搜索推荐系统

基于Python的智能游戏推荐系统，从Steam、IGN等平台获取最新游戏信息，提供个性化推荐和可视化游戏云图。

## 功能特性

- 🎮 **多平台爬取**：Steam、IGN游戏数据获取
- 🤖 **AI智能推荐**：大模型生成个性化游戏描述
- 🏆 **经典游戏推荐**：IGN高分经典游戏推荐（独立显示）
- 🌐 **游戏云图**：可视化游戏关系网络，支持近期游戏和经典游戏双云图
- 🎯 **详细信息弹窗**：点击游戏名称查看发行商、购买链接、评测链接等
- 🏷️ **类型筛选**：支持多种游戏类型选择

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

### 游戏推荐

1. 输入关键词（如"开放世界"、"角色扮演"）
2. 选择游戏类型（可多选）
3. 点击"获取推荐"
4. 查看**近期游戏推荐**和**IGN高分经典推荐**两个板块
5. **点击游戏名称**查看详细信息

### 游戏云图

系统提供两个独立的游戏云图：

| 云图类型 | 说明 | 配色 |
|---------|------|------|
| **近期游戏云图** | 基于搜索结果的近期游戏关系网络 | 蓝紫色渐变 |
| **经典游戏云图** | IGN高分经典游戏关系网络 | 粉紫色渐变 |

云图功能：
- 点击节点高亮显示相关联的游戏和类型
- 滚轮缩放
- 拖拽移动
- 点击"刷新图数据"按钮重新加载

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
├── graph_builder.py       # 游戏云图构建器（支持双云图）
├── requirements.txt       # 依赖
├── .env.example          # 环境变量示例
├── crawlers/             # 爬虫模块
│   ├── steam_crawler.py
│   ├── ign_crawler.py    # 包含IGN高分经典游戏数据库
│   └── game_detail_crawler.py
├── llm/                  # AI模型模块
├── templates/
│   └── index.html        # 前端页面（三标签页）
└── utils/                # 工具函数
```

## API 端点

### 游戏推荐

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/games/recommend` | POST | 获取游戏推荐（含近期游戏和经典游戏） |
| `/api/games/detail` | POST | 获取游戏详细信息 |
| `/api/games/<app_id>/detail` | GET | 获取Steam游戏详情 |
| `/api/health` | GET | 健康检查 |

### 游戏云图

#### 近期游戏云图

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/graph` | GET | 获取近期游戏云图数据 |
| `/api/graph/games` | GET | 获取所有近期游戏 |
| `/api/graph/genres` | GET | 获取近期游戏类型分布 |
| `/api/graph/genre/<genre>` | GET | 按类型获取近期游戏 |
| `/api/graph/refresh` | POST | 刷新近期游戏云图 |

#### 经典游戏云图

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/graph/classic` | GET | 获取经典游戏云图数据 |
| `/api/graph/classic/games` | GET | 获取所有经典游戏 |
| `/api/graph/classic/genres` | GET | 获取经典游戏类型分布 |
| `/api/graph/classic/genre/<genre>` | GET | 按类型获取经典游戏 |
| `/api/graph/classic/refresh` | POST | 刷新经典游戏云图 |

## 注意事项

- 遵守各平台使用条款，合理设置请求频率
- 真实AI API会产生费用，请合理控制调用量
- 生产环境请禁用调试模式

## 许可证

MIT License
