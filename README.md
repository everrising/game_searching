# 游戏搜索推荐系统

基于Python的智能游戏推荐系统，从Steam、IGN等平台获取最新游戏信息，根据用户偏好提供个性化推荐。

## 功能特性

- 🎮 **多平台爬取**：支持Steam、IGN游戏数据获取
- 🤖 **AI智能推荐**：基于大模型生成个性化游戏描述
- 🌐 **Web界面**：支持关键词搜索和类型筛选
- 📊 **数据统计**：实时显示各平台游戏数量
- 🎯 **评分排序**：按AI相关性打分从高到低排列

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API

复制环境变量模板：

```bash
copy .env.example .env
```

编辑 `.env` 文件配置API：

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

访问 http://localhost:5000 即可使用。

## 使用方式

1. **输入关键词**：如"开放世界"、"角色扮演"
2. **选择类型**：点击游戏类型标签
3. **获取推荐**：点击"获取推荐"按钮

结果页面将显示：
- 各平台游戏数量统计
- AI评分（按相关性从高到低排列）
- 个性化游戏描述

## 配置说明

| 环境变量 | 说明 | 默认值 |
|---------|------|--------|
| `MODEL_PROVIDER` | AI模型提供商 | `mock` |
| `API_KEY` | API密钥 | 无 |
| `MODEL_NAME` | 模型名称 | 各提供商默认 |
| `FLASK_DEBUG` | 调试模式 | `true` |

## 项目结构

```
game_searching/
├── app.py              # Flask应用
├── main.py             # 启动脚本
├── requirements.txt    # 依赖
├── .env.example       # 环境变量示例
├── crawlers/          # 爬虫模块
├── llm/               # AI模型模块
├── templates/         # 前端页面
└── utils/             # 工具函数
```

## 注意事项

- 请遵守各平台的使用条款，合理设置请求频率
- 使用真实AI API会产生费用，请合理控制调用量
- 生产环境请禁用调试模式（`FLASK_DEBUG=false`）

## 许可证

MIT License
