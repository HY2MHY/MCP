# Obsidian 本地知识检索 MCP

> 让 AI 客户端在不上传知识库的前提下，检索、读取并沿双向链接浏览本地 Obsidian Vault。

**项目状态：** 可运行原型（public-safe reconstruction）  
**个人职责：** 独立完成产品边界、检索逻辑、MCP 工具设计、测试与文档  
**项目来源：** 对 2026 年暑期自动化项目中“知识检索 MCP”模块的去敏重构；不包含公司数据、群聊原文、人员信息、飞书标识或密钥。

[English](README.md) · [双语文档索引](docs/README.md) · [架构说明](docs/ARCHITECTURE.zh-CN.md) · [评测设计](docs/EVALUATION.zh-CN.md) · [失败分析](docs/FAILURE_ANALYSIS.zh-CN.md)

## 业务问题与目标用户

**业务问题：** 个人项目和研究笔记不断增长后，AI 助手要么只能看到当前文件，要么需要把整个知识库交给第三方索引，导致检索效率、上下文成本与隐私之间出现冲突。

**目标用户：** 使用 Obsidian 管理项目、研究和会议记录，并希望让 Codex、Claude Desktop 等 MCP 客户端安全读取本地知识的个人用户与小型团队。

## 解决方案

Obsidian 适合沉淀个人知识，但 AI 客户端经常面临三个问题：

1. 不能安全地把整个 Vault 上传到第三方向量库；
2. 只返回整篇笔记会浪费上下文，也缺乏来源定位；
3. 普通关键词检索难以处理中文短语、标题权重和 Wiki 双向链接。

本项目将这些需求收敛为 5 个只读 MCP 工具：先检索相关小节，再读取证据，最后沿 `[[wikilink]]` 继续探索。

## 60 秒看懂亮点

- **本地优先：** 无外部 API、无云端索引、无 API Key；只读取指定 Vault。
- **可解释检索：** 精确短语、标题、小节标题、英文 token、中文 2-gram 分项计分。
- **上下文友好：** 小节级返回、700 字摘要、分页、25,000 字符上限。
- **安全边界：** 隐藏目录排除、路径穿越拦截、返回相对路径、全部工具标记只读。
- **工程证据：** MCP SDK 2.x、结构化输出、合成示例库、单元测试和进程内协议测试。

## Demo

仓库提供不含真实信息的合成 Vault 与可复现调用结果，见 [中文 Demo](demo/README.zh-CN.md)。无需配置任何 API Key 即可完成演示。

## 工具设计

| 工具 | 典型场景 | 关键返回 |
|---|---|---|
| `obsidian_search_notes` | “暑期项目里有哪些人工复核设计？” | 路径、小节、摘要、分数、分页 |
| `obsidian_read_note` | 打开某条结果核对证据 | 原文、标签、截断状态 |
| `obsidian_list_notes` | 按目录或标签浏览 | 标题、路径、标签 |
| `obsidian_find_backlinks` | 找到会议纪要或后续决策 | 引用来源与链接文本 |
| `obsidian_vault_stats` | 判断 Vault 规模 | 笔记数、链接数、热门标签 |

## 架构

```mermaid
flowchart LR
    C[MCP Client] -->|stdio| S[MCPServer 2.x]
    S --> T[5 read-only tools]
    T --> E[Deterministic retrieval engine]
    E --> P[Safe path resolver]
    E --> R[Section ranker]
    E --> G[Wiki-link graph]
    P --> V[(Local Obsidian Vault)]
    R --> V
    G --> V
```

确定性部分负责路径、安全、切块、打分和分页；LLM 只负责决定何时调用哪个工具以及如何综合证据。项目没有把“模型会说话”包装成 RAG，也不使用模型自报置信度。

## 快速开始

需要 Python 3.10+ 与 `uv`：

```bash
uv sync --extra dev
export OBSIDIAN_VAULT_PATH="/你的/Obsidian Vault/绝对路径"
uv run mcp dev src/obsidian_knowledge_mcp/server.py
```

使用仓库自带的合成 Vault：

```bash
export OBSIDIAN_VAULT_PATH="$PWD/examples/sample_vault"
uv run mcp dev src/obsidian_knowledge_mcp/server.py
```

测试与静态检查：

```bash
uv run pytest
uv run ruff check .
```

## 已验证与未验证

已验证：本地 Markdown 检索、中文 2-gram、目录/标签筛选、分页、按标题读取、Wiki 反向链接、隐藏目录排除、路径越界阻断、MCP 工具发现和结构化输出。

尚未验证：大型 Vault 的长期性能、跨设备同步冲突、嵌入检索相对基线、远程多租户部署。因此本项目准确标注为“本地原型”，不声称生产化。

## 隐私声明

仓库只包含合成示例数据。原暑期项目中的公司 Base 标识、人员、聊天记录、内部规则、业务规模和鉴权配置均未复制进来。
