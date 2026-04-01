# Ripples - 事件驱动型智能投研平台

基于多模态知识图谱政策事件驱动的智能投研平台，借鉴中信证券与星环科技联合研发的《基于多模态知识图谱政策事件驱动的智能投研技术研究与应用》课题成果，结合北大DataFlow框架、Three.js 3D可视化以及OpenClaw MCP协议。

## 核心创新

不自建Agent，而是将涟漪引擎封装为标准MCP工具，接入OpenClaw生态（27.8万+星标），享受微信/飞书等现成入口及1.3万+技能生态。

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                 OpenClaw生态（外部，复用）                    │
│  用户入口：微信 / 飞书 / QQ / Web UI                         │
│  Agent编排：意图解析、任务规划、结果推送                     │
│  心跳机制：定时任务自动触发                                  │
│  Skills生态：1.3万+可组合技能                               │
└─────────────────────────────────────────────────────────────┘
                  MCP协议（标准接口）
┌─────────────────────────────────────────────────────────────┐
│                    你的涟漪系统（本方案）                     │
├─────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────────────┐  │
│  │  MCP Server（工具暴露层）                              │  │
│  │  • ripple_propagate    # 核心工具                     │  │
│  │  • get_entity_info     # 辅助工具                     │  │
│  │  • get_historical_impact # 辅助工具                   │  │
│  └───────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │
│  │ 服务层          │  │ 算法层          │  │ 数据层      │  │
│  │ FastAPI         │  │ DataFlow NLP    │  │ Neo4j       │  │
│  │ WebSocket       │  │ 涟漪传播引擎    │  │ PostgreSQL  │  │
│  │ Celery+Redis    │  │ 量化回测        │  │ Redis       │  │
│  └─────────────────┘  └─────────────────┘  └─────────────┘  │
├─────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────────────┐  │
│  │  Three.js 3D可视化（独立Web界面，供人工探索）          │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## 功能特性

### 1. 事件探索
- 多源事件采集（新闻、社交媒体、财报、政策公告）
- 智能事件分类与情感分析
- 事件影响评估与传播路径分析

### 2. 涟漪传播分析
- 基于知识图谱的实体关系建模
- 拓扑排序传播算法（支持最大5跳传播）
- 实时影响分数计算与可视化

### 3. 股票筛选器
- 基于事件敏感度的股票筛选
- 多维度估值指标过滤
- 行业表现对比分析

### 4. 知识图谱浏览器
- 半导体产业链实体关系可视化
- 交互式图谱探索与查询
- 实体详情与关联路径展示

### 5. MCP集成
- 标准Model Context Protocol接口
- 支持OpenClaw生态调用
- 微信/飞书等即时通讯工具接入

### 6. 3D可视化
- 分层球面布局展示影响传播
- 实时节点交互与动画效果
- 路径高亮与详情展示

### 7. DataFlow集成状态
- **当前阶段**: Phase 1 - 探索验证
- **集成策略**: 三阶段渐进式集成（探索 → 包装器 → 深度集成）
- **现有服务**: Mock DataFlow API运行于 http://localhost:8080
- **探索脚本**: `scripts/explore_dataflow.py` 用于测试DataFlow Python API
- **目标**: 1-2周内完成能力验证，保持向后兼容

## 技术栈

### 后端
- Python 3.10+
- FastAPI + Uvicorn
- Neo4j (知识图谱)
- PostgreSQL (关系数据)
- Redis (缓存与消息队列)
- NetworkX (图算法)
- Celery (异步任务)
- MCP SDK (AI工具协议)
- DataFlow (北大事件分析框架，集成进行中)

### 前端
- React 18 + TypeScript
- Three.js + React Three Fiber (3D可视化)
- Ant Design (UI组件)
- Tailwind CSS (样式)
- Vite (构建工具)

### 数据源
- Tushare Pro (A股数据)
- Yahoo Finance (美股数据)
- 公开新闻与社交媒体API

## 快速开始

### 1. 环境准备

```bash
# 复制环境变量文件
cp .env.example .env

# 编辑.env文件，配置您的API密钥
# OPENAI_API_KEY=your_key_here
# TUSHARE_TOKEN=your_token_here
```

### 2. 使用Docker Compose启动

```bash
docker-compose up -d
```

服务启动后：
- 后端API: http://localhost:8000
- 前端应用: http://localhost:3001
- Neo4j Browser: http://localhost:7474 (用户: neo4j, 密码: ripples123)
- PostgreSQL: localhost:5432 (数据库: ripples, 用户: ripples, 密码: ripples123)

### 3. 初始化数据

```bash
# 进入后端容器
docker exec -it ripples-backend bash

# 运行数据初始化脚本
python scripts/init_sample_data.py
```

### 4. 配置OpenClaw集成

在OpenClaw配置文件(`~/.openclaw/openclaw.json`)中添加：

```json
{
  "mcp": {
    "servers": {
      "ripple-engine": {
        "command": "python",
        "args": ["-m", "mcp_server"],
        "env": {
          "NEO4J_URI": "bolt://localhost:7687",
          "NEO4J_USER": "neo4j",
          "NEO4J_PASSWORD": "${NEO4J_PASSWORD}"
        }
      }
    }
  }
}
```

## 使用示例

### Web界面使用
1. 打开 http://localhost:3001
2. 在"涟漪分析器"页面输入事件文本和目标股票
3. 查看3D可视化传播路径和影响分数

### OpenClaw集成使用
1. 在微信中向OpenClaw发送消息：
   ```
   分析特朗普最新推特对台积电的影响
   ```
2. OpenClaw自动调用涟漪引擎并返回分析结果
3. 结果自动格式化为自然语言回复

### API调用示例

```bash
# 分析事件影响
curl -X POST http://localhost:8000/api/v1/ripple/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "event_text": "特朗普宣布对芯片加征关税",
    "target_entity": "TSM",
    "target_type": "stock"
  }'

# 获取股票信息
curl -X GET "http://localhost:8000/api/v1/stocks/TSM"

# 搜索事件
curl -X GET "http://localhost:8000/api/v1/events?q=芯片"
```

## 项目结构

```
ripples/
├── backend/                    # FastAPI后端
│   ├── app/
│   │   ├── api/              # API端点
│   │   ├── core/             # 核心配置
│   │   ├── models/           # SQLAlchemy模型
│   │   ├── schemas/          # Pydantic模式
│   │   └── services/         # 业务逻辑
│   ├── mcp_server/           # MCP服务器
│   ├── pyproject.toml        # Python依赖
│   └── Dockerfile
├── frontend/                  # React前端
│   ├── src/
│   │   ├── components/       # 可复用组件
│   │   ├── pages/           # 页面组件
│   │   └── App.tsx          # 主应用
│   ├── package.json          # Node.js依赖
│   └── Dockerfile
├── data/
│   └── sql/                  # 数据库初始化脚本
├── scripts/                  # 工具脚本
│   └── explore_dataflow.py   # DataFlow探索脚本
├── docker-compose.yml        # 多服务编排
├── .env.example              # 环境变量模板
└── README.md                 # 本文档
```

## 开发指南

### 后端开发

```bash
# 进入backend目录
cd backend

# 安装依赖（使用Poetry）
poetry install

# 激活虚拟环境
poetry shell

# 运行开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端开发

```bash
# 进入frontend目录
cd frontend

# 安装依赖
pnpm install

# 运行开发服务器
pnpm run dev
```

### 测试

```bash
# 运行后端测试
cd backend
pytest

# 运行前端测试
cd frontend
pnpm test
```

## 性能指标

- NLP解析延迟: <2秒/事件
- 涟漪传播延迟: <500ms
- 3D渲染帧率: >30fps (节点数<200)
- 知识图谱规模: 500+实体, 300+关系 (半导体产业链)
- API响应时间: <100ms (缓存命中)

## 部署

### 生产环境部署

1. 配置生产环境变量
2. 使用Nginx反向代理
3. 启用SSL/TLS加密
4. 配置数据库备份
5. 设置监控告警

```bash
# 构建生产镜像
docker-compose -f docker-compose.prod.yml build

# 启动生产服务
docker-compose -f docker-compose.prod.yml up -d
```

### Kubernetes部署

Kubernetes部署配置文件位于`k8s/`目录（待完善）。

## 许可证

MIT License

## 致谢

- 中信证券与星环科技《基于多模态知识图谱政策事件驱动的智能投研技术研究与应用》课题
- 北京大学DataFlow框架
- OpenClaw MCP协议与生态
- Three.js社区