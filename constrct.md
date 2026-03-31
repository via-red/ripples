
genlaw生态，不自建Agent）
## 发布日期：2026年3月31日

---

## 一、项目概述

### 1.1 项目定位

本方案借鉴中信证券与星环科技联合研发的《基于多模态知识图谱政策事件驱动的智能投研技术研究与应用》课题成果（2022年上交所ITRDC一等奖，回测超额收益25.36%），结合北大DataFlow框架、Three.js 3D可视化以及OpenClaw MCP协议，构建一套**一人可开发、可被OpenClaw生态调用**的事件驱动型智能投研平台。

**核心创新**：不自建Agent，而是将自己的涟漪引擎封装为标准MCP工具，接入全球最大的AI Agent生态（OpenClaw 27.8万+星标），享受微信/飞书等现成入口及1.3万+技能生态。

### 1.2 技术先进性验证

- **NVIDIA AI-Q Research Assistant蓝图**：采用相同的Agentic范式（主动推理、工具调用）
- **同花顺iFinD MCP**：已为OpenClaw提供专业金融数据工具，验证了MCP在投研领域的可行性
- **国内券商实践**：广发、国元、国金已启动类OpenClaw应用，本方案直接对齐行业标准

### 1.3 核心指标

| 指标 | 目标值 |
|------|--------|
| 开发周期 | 3.5个月（一人全职） |
| 知识图谱规模 | 500+实体，300+关系（半导体产业链） |
| NLP解析延迟 | <2秒/事件 |
| 涟漪传播延迟 | <500ms |
| 3D渲染帧率 | >30fps |
| 回测超额收益 | >15%（对标中信25.36%） |

---

## 二、系统总体架构

### 2.1 架构分层

```
┌─────────────────────────────────────────────────────────────┐
│                 OpenClaw生态（外部，复用）                    │
│  63 用户入口：微信 / 飞书 / QQ / Web UI                       │
│  63 Agent编排：意图解析、任务规划、结果推送                   │
│  63 心跳机制：定时任务自动触发                                │
│  63 Skills生态：1.3万+可组合技能                             │
└─────────────────────────────────────────────────────────────┘
                              63 MCP协议（标准接口）
┌─────────────────────────────────────────────────────────────┐
│                    你的涟漪系统（本方案）                     │
├─────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────────────┐  │
│  │  MCP Server（工具暴露层）                              │  │
│  │  63 ripple_propagate    # 核心工具                     │  │
│  │  63 get_entity_info     # 辅助工具                     │  │
│  │  63 get_historical_impact # 辅助工具                   │  │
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

### 2.2 数据流说明

**被动调用流**（OpenClaw触发）：
1. 用户在微信发送：“分析特朗普推特对台积电的影响”
2. OpenClaw解析意图 → 调用MCP工具`ripple_propagate`
3. 你的MCP Server接收 → 触发DataFlow解析 → 涟漪传播 → 返回结果
4. OpenClaw将结果格式化为自然语言 → 推回微信

**主动监测流**（OpenClaw心跳触发）：
1. OpenClaw配置定时任务（如每5分钟检查POTUS推特）
2. 检测到新推文 → 自动调用`ripple_propagate`
3. 结果推送到预设群聊或生成报告

**人工探索流**（Web界面）：
1. 研究员打开3D可视化界面
2. 手动输入事件和股票代码
3. 系统返回影响程度并高亮传导路径

---

## 三、详细模块设计

### 3.1 知识图谱模块（Neo4j + NetworkX）

**一期范围**：半导体产业链（500+实体，300+关系）

| 实体类型 | 示例 | 数量 |
|---------|------|------|
| 行业/板块 | 半导体设计、制造、封测 | 15 |
| 上市公司 | 台积电、英伟达、英特尔、AMD | 50 |
| 产品 | GPU、CPU、存储芯片、光刻机 | 80 |
| 关系 | 供应、竞争、股权 | 300+ |

**关系权重设定**（参考中信方案）：
- 上游供应 → 下游：权重 = 营收占比（0.6-0.9），极性 +1
- 竞争替代：权重 = 市场份额对比（0.3-0.7），极性 -1
- 股权关联：权重 = 持股比例，极性 +1
- 行业归属：权重 = 1.0，极性 +1

**数据来源**：
- Tushare Pro（A股公司信息、财务数据）
- Yahoo Finance（美股）
- 年报PDF（巨潮资讯网爬虫）

### 3.2 NLP解析模块（北大DataFlow）

**流水线设计**（可在DataFlow-WebUI拖拽完成）：

```
输入文本 
  → 预处理算子（去噪、繁转简）
  → LLM生成算子（实体抽取，prompt见下文）
  → 评估算子（情感分析，输出-1~1）
  → 过滤算子（确定性<0.6则丢弃）
  → 输出结构化冲击向量
```

**Prompt示例**（实体抽取）：
```
从以下新闻中抽取实体（公司/行业/商品）、情感极性（positive/negative/neutral）、强度（0-1）、确定性（0-1）。输出JSON数组。
新闻：{text}
```

**影响因子计算**（参考中信）：
```
影响因子值 = 板块权重 × 新闻热度 × 情感强度 × (1 + 来源权威系数)
```
- 板块权重：预设（核心环节高）
- 新闻热度：min(1.0, 相关新闻数/50)
- 来源权威系数：总统推特0.3，官方机构0.2，一般新闻0

### 3.3 涟漪传播算法模块

**核心算法**（Python + NetworkX）：

```python
class RippleEngine:
    def __init__(self, graph: nx.DiGraph):
        self.graph = graph
        self.topological_order = list(nx.topological_sort(graph))
    
    def propagate(self, source_impacts: dict, max_hops=5, decay=0.62):
        impacts = {n:0.0 for n in self.graph.nodes}
        for src,val in source_impacts.items():
            impacts[src] = val
        # 按拓扑序传播
        for node in self.topological_order:
            if abs(impacts[node]) < 0.01: continue
            for succ in self.graph.successors(node):
                w = self.graph[node][succ].get('weight',0.5)
                pol = self.graph[node][succ].get('polarity',1)
                hop = nx.shortest_path_length(self.graph, list(source_impacts.keys())[0], node)
                transmit = impacts[node] * w * pol * (decay**(hop+1))
                impacts[succ] += transmit
        return impacts
```

**环路处理**：当检测到环路时，将环中有值的节点向下游再传播一轮（与中信方案一致）。

### 3.4 3D可视化模块（Three.js）

**布局算法**：分层球面布局（震源层半径2.5，一层4.5，二层6.5，目标层4.0）

**视觉设计**：

| 节点类型 | 颜色 | 特效 |
|---------|------|------|
| 震源 | 蓝色 (#3b82f6) | 发光+扩散波纹 |
| 一级传导 | 绿色 (#22c55e) | 标准 |
| 二级传导 | 橙色 (#f97316) | 标准 |
| 目标股票 | 红色 (#ef4444) | 放大1.2倍 |
| 高亮路径 | 金色连线 (#ffaa44) | 脉冲小球移动 |

**交互功能**：鼠标悬停显示详情、点击高亮邻居、右键旋转、滚轮缩放、搜索框定位、重置视图。

### 3.5 MCP Server模块（接入OpenClaw）

#### 3.5.1 MCP工具定义

```python
# mcp_server/tools.py
from mcp.server import Server

server = Server("ripple-engine")

@server.list_tools()
async def list_tools():
    return [
        {
            "name": "ripple_propagate",
            "description": "分析突发事件对目标股票的影响程度和传导路径",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "signal_text": {"type": "string"},
                    "target_stock": {"type": "string"}
                },
                "required": ["signal_text", "target_stock"]
            }
        },
        {
            "name": "get_entity_info",
            "description": "获取知识图谱中实体的详细信息",
            "inputSchema": {...}
        },
        {
            "name": "get_historical_impact",
            "description": "获取历史事件对某股票的影响记录",
            "inputSchema": {...}
        }
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "ripple_propagate":
        result = ripple_engine.analyze(
            arguments["signal_text"], 
            arguments["target_stock"]
        )
        return {"content": [{"type": "text", "text": json.dumps(result)}]}
```

#### 3.5.2 OpenClaw配置

在`~/.openclaw/openclaw.json`中添加：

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

配置完成后，OpenClaw Agent即可自动发现并调用你的涟漪工具。

#### 3.5.3 用户交互示例

**微信对话**：
```
用户: 分析特朗普最新推特对台积电的影响
OpenClaw: [调用 ripple_propagate]
返回: 
6363 影响程度：-0.73（负向显著）
6363 传导路径：特朗普推特 → 芯片关税 → 半导体行业 → 台积电
6363 建议：关注今晚美股开盘，历史类似事件5日跌幅约8%
```

---

## 四、开发计划与里程碑

| 阶段 | 周期 | 任务 | 交付物 | 验收标准 |
|------|------|------|--------|---------|
| **P0: 环境搭建** | 3天 | 安装Neo4j、DataFlow、FastAPI | Docker-compose.yml | 所有服务可一键启动 |
| **P1: 图谱构建** | 2周 | 采集50家公司、构建300+关系 | Neo4j数据库 | 可查询任意产业链路径 |
| **P2: DataFlow流水线** | 2周 | 搭建NLP解析流水线 | 可调用的API | 输入新闻输出冲击向量 |
| **P3: 传播算法** | 2周 | 实现涟漪引擎+单元测试 | Python模块 | 手工事件验证准确率>70% |
| **P4: 3D前端** | 3周 | Three.js场景+交互 | Web页面 | 支持节点悬停、路径高亮 |
| **P5: MCP Server** | 1周 | 实现MCP协议接口 | MCP Server | 可被OpenClaw调用 |
| **P6: 量化回测** | 1周 | Backtrader回测 | 回测报告 | 2018-2022超额收益>10% |
| **P7: 集成测试** | 1周 | 端到端联调 | 完整演示 | 10秒内完成一次分析 |

**总工期**：约3.5个月（一人全职）

---

## 五、技术栈清单

### 后端
- Python 3.10+
- FastAPI + Uvicorn
- Celery + Redis
- NetworkX + Neo4j
- DataFlow (北大开源)
- Backtrader
- MCP SDK

### 前端
- React 18 + TypeScript
- Three.js r128+
- CSS2DRenderer
- OrbitControls
- Axios

### 数据源
- Tushare Pro (A股)
- Yahoo Finance (美股)
- AkShare (备用)

### 部署
- Docker Compose
- Nginx (可选)

---

## 六、经济价值评估

| 价值维度 | 量化指标 | 实现周期 |
|---------|---------|---------|
| **效率提升** | 因子挖掘周期从90天→7天 | 即时 |
| **人力替代** | 替代50%初级研究员工作 | 3-6个月 |
| **超额收益** | 年化12-25%（对标中信） | 需回测验证 |
| **风险管理** | 极端行情回撤减少30% | 事件驱动 |
| **商业化** | SaaS服务100-400万/年 | 1-2年 |

**开发成本估算**：一人全职3.5个月，硬件+API费用<2万元。

---

## 七、风险与应对

| 风险 | 概率 | 应对策略 |
|------|------|---------|
| 数据获取困难 | 中 | 先用Tushare + 人工补充核心关系 |
| 传播系数不准 | 中 | 网格搜索+历史事件回测校准 |
| 3D性能瓶颈 | 低 | 节点数<200，使用BufferGeometry |
| LLM API成本 | 中 | 初期用GPT-4o-mini，后期微调小模型 |
| OpenClaw依赖 | 低 | 开源项目，可自托管，无供应商锁定 |
| MCP协议变更 | 低 | 官方稳定版本，社区广泛使用 |

---

## 八、总结

**最终方案核心**：
- **不做**：OpenClaw Agent自研、心跳机制、Subagent调度、长期记忆管理
- **做**：涟漪传播引擎、DataFlow NLP流水线、Neo4j知识图谱、3D可视化、MCP Server接口
- **依赖**：OpenClaw作为Agent编排层，负责交互入口、任务调度、结果推送

**一句话定位**：**你的涟漪系统 = OpenClaw生态中的专业金融分析工具**

**下一步行动**：
1. 按照P0阶段搭建开发环境
2. 选择半导体产业链作为首个验证场景
3. 先实现被动查询模式（Web界面 + MCP Server）
4. 与OpenClaw联调，完成微信/飞书接入
