# 配套代码工程

本文（`../从笔记到第二大脑-个人知识库完整技术方案.md`）的配套可运行代码。

## 文件清单

| 文件 | 作用 |
| :--- | :--- |
| `requirements.txt` | Python 依赖 |
| `.env.example` | 环境变量模板（复制为 `.env` 后修改） |
| `ingest.py` | 离线索引：Markdown 切片 → 向量化 → Chroma |
| `query.py` | 在线问答：混合检索 + Rerank + 带引用生成 |
| `ingest_incremental.py` | 增量索引：只处理变化的块 |
| `auto_file.py` | Inbox 自动归档脚本 |
| `sync_vault.sh` | Git 多端同步 |
| `backup.sh` | 异地备份 + 轮转 |
| `docker-compose.yml` | Qdrant + Ollama 容器化（可选） |
| `obsidian/*.json` | Obsidian 工作区配置模板 |

## 快速开始

```bash
# 1. 准备模型
ollama pull bge-m3
ollama pull qwen2.5:7b-instruct

# 2. 配置环境
cp .env.example .env
# 编辑 .env，把 VAULT_PATH 改成你的 vault 绝对路径

# 3. 安装依赖
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 4. 建索引
python ingest.py

# 5. 开始问答
python query.py "RAG 为什么需要重排？"
```

## Obsidian 配置

把 `obsidian/` 下的三个 JSON 复制到你的 `vault/.obsidian/` 目录，
然后安装 `Templater` 与 `Dataview` 两个社区插件，即可复现文章中的 L2 工作流。

## 硬件建议

- 最低：16 GB 内存、纯 CPU（qwen2.5:7b Q4 可跑，响应较慢）
- 推荐：8–16 GB 显存显卡（NVIDIA），问答延迟 2–5 秒
- 语料规模 < 10 万块时，Chroma 嵌入式足够；更大再切 Qdrant
