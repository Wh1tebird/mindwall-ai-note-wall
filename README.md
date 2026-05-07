# MindWall：会读心的 AI 便签墙

MindWall 是一个为「会读心的便签墙」编程任务实现的 AI Native 小产品。

用户可以像普通便签墙一样记录想法、任务、情绪或灵感。每次新增便签后，系统会结合当前便签和最近的历史便签，通过 LangGraph 工作流调用 LLM，生成一段“读心式反馈”，包括情绪洞察、隐藏主题、下一步建议和一句轻松吐槽。

我对“会读心”的理解不是猜测用户隐私，而是基于用户主动写下的内容，识别其中反复出现的情绪、压力和关注点，并给出自然、有趣、可行动的反馈。

---

## 1. 功能说明

已实现功能：

- 新增便签：用户可以输入想法、任务、情绪或灵感。
- 便签墙展示：以彩色便签卡片形式展示内容。
- 便签详情：点击便签后查看内容和 AI 反馈。
- 编辑便签：修改内容后可重新分析。
- 删除便签：支持删除不需要的便签。
- 重新分析：对已有便签再次触发 LLM 读心反馈。
- 后端持久化：便签和 AI 反馈保存到 SQLite，刷新页面不丢数据。
- LLM 反馈：新增或重读便签时触发模型调用。
- LangGraph 工作流：使用 `load_context -> generate_insight -> save_insight` 编排 AI 分析流程。

---

## 2. 技术栈

```text
前端：React + Vite
后端：FastAPI
数据库：SQLite
LLM 调用：LangChain ChatOpenAI / OpenAI-compatible API
工作流编排：LangGraph StateGraph
```

---

## 3. 项目结构

```text
mindwall-ai-note-wall/
├── backend/
│   ├── app/
│   │   ├── config.py      # 环境变量配置
│   │   ├── db.py          # SQLite 持久化
│   │   ├── graph.py       # LangGraph 工作流
│   │   ├── llm.py         # LLM 调用与 JSON 解析
│   │   ├── prompts.py     # 读心反馈 Prompt
│   │   └── schemas.py     # Pydantic 请求/响应模型
│   ├── main.py            # FastAPI 入口
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   └── styles.css
│   ├── package.json
│   └── vite.config.js
├── docs/
│   └── AI_COLLABORATION.md
├── .env.example
└── README.md
```

---

## 4. 启动方式

### 4.1 启动后端

进入后端目录：

```bash
cd backend
```

创建并激活虚拟环境：

```bash
python -m venv .venv
```

macOS / Linux：

```bash
source .venv/bin/activate
```

Windows PowerShell：

```bash
.venv\Scripts\Activate.ps1
```

安装依赖：

```bash
pip install -r requirements.txt
```

复制环境变量文件：

```bash
cp .env.example .env
```

Windows 也可以使用：

```bash
copy .env.example .env
```

编辑 `.env`，填入你的模型配置：

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=你的_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-4o-mini
ENABLE_LLM_FALLBACK=true
```

如果使用其他 OpenAI-compatible 服务，只需要替换：

```env
OPENAI_BASE_URL=对应服务的_base_url
MODEL_NAME=对应模型名称
```

启动后端：

```bash
uvicorn main:app --reload --port 8000
```

后端健康检查地址：

```text
http://localhost:8000/api/health
```

---

### 4.2 启动前端

另开一个终端，进入前端目录：

```bash
cd frontend
```

安装依赖：

```bash
npm install
```

启动前端：

```bash
npm run dev
```

浏览器打开：

```text
http://localhost:5173
```

Vite 已配置开发代理，前端访问 `/api/*` 会自动转发到：

```text
http://localhost:8000
```

---

## 5. 使用流程

1. 在左侧输入框写下一张便签。
2. 点击「贴到墙上并触发 AI」。
3. 系统会保存便签，并触发 LangGraph 工作流。
4. 中间区域展示彩色便签卡片。
5. 右侧区域展示 AI 读心反馈。
6. 刷新浏览器后，便签和反馈仍然保留。
7. 可以继续编辑、删除或点击「重读」重新分析便签。

---

## 6. LangGraph 工作流设计

每次新增或重读便签时，后端会执行以下流程：

```text
START
  -> load_context
  -> generate_insight
  -> save_insight
  -> END
```

各节点职责如下：

```text
load_context：
读取当前便签和最近历史便签，为 LLM 提供上下文。

generate_insight：
调用 LLM，要求模型输出结构化 JSON 反馈。

save_insight：
解析模型结果，并将 AI 反馈写回 SQLite。
```

这个设计的核心原因是：LLM 不是作为一个独立聊天框存在，而是嵌入到“贴便签”这个产品动作中。用户每新增一条内容，系统都会自动完成一次“读取上下文 -> 生成反馈 -> 保存结果”的 AI 工作流。

---

## 7. LLM 调用说明

本项目的正式 LLM 调用链路是：

```text
用户新增便签
  -> FastAPI 接口
  -> LangGraph 工作流
  -> LangChain ChatOpenAI
  -> OpenAI-compatible API
  -> 解析 JSON
  -> 保存到 SQLite
  -> 返回给前端展示
```

LLM 被要求只输出 JSON，示例格式如下：

```json
{
  "mood": "有点紧绷但想推进",
  "tags": ["任务压力", "项目", "自我管理"],
  "insight": "你的便签里反复出现截止时间和未完成任务，说明你现在最需要的不是更多计划，而是降低启动成本。",
  "suggestion": "现在只做一个 15 分钟内能完成的小动作，比如先写 README 的启动方式。",
  "question": "这件事真正卡住你的，是不知道怎么做，还是害怕做得不够好？",
  "funny_comment": "你的便签墙看起来像一个正在开会的大脑，每张纸都在抢麦。",
  "color": "orange"
}
```

后端会对模型输出进行 JSON 解析，并将结果保存到数据库中。

---

## 8. 数据持久化说明

任务要求中提到「有后端，刷新不丢数据」。本项目使用 SQLite 保存业务数据。

默认数据库位置：

```text
backend/data/mindwall.db
```

保存内容包括：

- 便签正文
- 便签颜色
- AI 情绪判断
- AI 标签
- AI 洞察
- AI 建议
- AI 追问
- AI 趣味吐槽
- LLM 原始输出
- 创建时间和更新时间

因此浏览器刷新、前端重启、后端重启后，便签和 AI 反馈仍然存在。

---

## 9. fallback 说明

为了让项目在没有 API Key 的情况下也能展示完整交互，我保留了本地 fallback 机制：

```env
ENABLE_LLM_FALLBACK=true
```

当 API Key 缺失、网络异常或模型调用失败时，系统会使用本地规则生成一段 demo 反馈，保证前端和后端流程可以跑通。

如果需要验证真实 LLM 调用，可以在 `.env` 中设置：

```env
ENABLE_LLM_FALLBACK=false
```

此时如果模型配置错误，接口会直接暴露调用失败，方便确认是否真的接入了 LLM。

---

## 10. 核心接口

后端提供的主要接口如下：

```text
GET    /api/health
POST   /api/notes
GET    /api/notes
GET    /api/notes/{note_id}
PUT    /api/notes/{note_id}
DELETE /api/notes/{note_id}
POST   /api/notes/{note_id}/reanalyze
```

其中：

```text
POST /api/notes
```

用于新增便签，并触发一次 AI 分析。

```text
POST /api/notes/{note_id}/reanalyze
```

用于对已有便签重新触发 LLM 分析。

---

## 11. 设计取舍

### 为什么使用 API 模型，而不是本地大模型？

这次任务重点是完成一个可运行的 AI Native 产品闭环，而不是本地模型部署。如果直接使用本地大模型，会引入模型下载、显存、CUDA、量化和推理速度等额外问题，影响评审快速运行。

因此我选择 OpenAI-compatible API 方案，让项目更容易在本地跑起来。

### 为什么使用 SQLite？

SQLite 不需要额外安装数据库服务，适合本地小型应用。它足够满足本任务中“刷新不丢数据”的要求，也能降低评审运行成本。

### 为什么使用 LangGraph？

“新增便签 -> 读取历史便签 -> 调用 LLM -> 保存反馈”本身就是一个多步骤流程。使用 LangGraph 可以把每个步骤拆成清晰节点，方便后续扩展长期记忆、情绪趋势分析、每日总结等功能。

### 为什么没有做登录和多用户？

这是一个 2–3 小时的小型编程任务。登录、多用户、权限管理和云部署会增加复杂度，但不是这个题目的核心。所以本项目优先保证单用户本地场景下的完整产品闭环。

---

## 12. AI 协作记录

我在开发过程中使用 AI 辅助完成了以下工作：

1. 需求拆解：将「会读心的便签墙」拆解成可实现的 MVP。
2. 架构设计：确定 React + FastAPI + SQLite + LangGraph 的整体结构。
3. Prompt 设计：让模型输出结构化 JSON，方便后端解析和前端展示。
4. 代码生成与调整：在基础代码上补充持久化、CORS、编辑、删除、重读等功能。
5. README 整理：补充启动方式、设计思路、LLM 调用链路和边界说明。

最终的产品定义、技术选型、功能取舍和提交内容由我确认。

---

## 13. 可扩展方向

后续可以继续扩展：

- 增加拖拽便签排序。
- 增加按标签筛选便签。
- 增加情绪趋势统计图。
- 增加“今日总结”功能，让 AI 总结整面墙。
- 增加 LangGraph checkpoint，方便调试每次读心流程。
- 增加本地 Ollama 模型作为可选 provider。
- 增加多用户和登录功能。
- 增加云端部署版本。

---

## 14. 提交说明

提交前请确认不要提交以下内容：

```text
backend/.venv/
backend/.env
backend/data/mindwall.db
frontend/node_modules/
```

建议提交：

```text
backend/app/
backend/main.py
backend/requirements.txt
frontend/src/
frontend/package.json
frontend/vite.config.js
.env.example
README.md
docs/AI_COLLABORATION.md
```

`.env` 文件中可能包含 API Key，不应提交到代码仓库或压缩包中。评审运行时可以根据 `.env.example` 自行创建 `.env`。
