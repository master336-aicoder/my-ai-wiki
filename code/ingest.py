"""把 vault 中的 Markdown 切片、向量化并写入 Chroma。

用法：
    cp .env.example .env   # 修改 VAULT_PATH
    python ingest.py
"""
import hashlib
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

load_dotenv()
VAULT = Path(os.environ["VAULT_PATH"])
PERSIST = os.environ.get("CHROMA_PERSIST_DIR", "./chroma_db")
CHUNKS_JSON = os.environ.get("CHUNKS_JSON", "./chunks.json")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "bge-m3")
CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", 600))
CHUNK_OVERLAP = int(os.environ.get("CHUNK_OVERLAP", 90))

# 按 Markdown 标题层级切分，并把标题注入元数据
header_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[("#", "h1"), ("##", "h2"), ("###", "h3")],
    strip_headers=False,
)
# 再对过长的块做二次切分
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=["\n\n", "\n", "。", "，", " ", ""],
)


def parse_frontmatter(text: str) -> dict:
    """极简 YAML frontmatter 解析（仅取扁平的 key: value）。"""
    meta = {}
    if text.startswith("---"):
        head, _, _ = text[3:].partition("\n---")
        for line in head.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta


def build_documents() -> list[Document]:
    docs = []
    for path in VAULT.rglob("*.md"):
        if any(part.startswith(".") for part in path.parts):  # 跳过 .obsidian 等隐藏目录
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        fm = parse_frontmatter(text)
        base_meta = {
            "source": str(path.relative_to(VAULT)),
            "title": fm.get("title", path.stem),
            "tags": fm.get("tags", ""),
            "status": fm.get("status", ""),
        }
        for section in header_splitter.split_text(text):
            section.metadata.update(base_meta)
            docs.extend(text_splitter.split_documents([section]))

    # 稳定 ID：source + 序号 + 内容前缀，保证重复运行不会产生漂移
    for i, d in enumerate(docs):
        d.metadata["chunk_id"] = hashlib.md5(
            f"{d.metadata['source']}::{i}::{d.page_content[:50]}".encode()
        ).hexdigest()
    return docs


def main():
    docs = build_documents()
    if not docs:
        raise SystemExit(f"在 {VAULT} 下没有找到任何 Markdown 笔记，请检查 VAULT_PATH。")
    print(f"共切分出 {len(docs)} 个文本块")

    # 保存纯文本语料，供 query.py 构建 BM25
    with open(CHUNKS_JSON, "w", encoding="utf-8") as f:
        json.dump(
            [
                {
                    "id": d.metadata["chunk_id"],
                    "text": d.page_content,
                    "metadata": d.metadata,
                }
                for d in docs
            ],
            f,
            ensure_ascii=False,
            indent=2,
        )

    embedding = OllamaEmbeddings(model=EMBED_MODEL)
    # 全量重建：先清空旧库，避免重复累积
    if os.path.isdir(PERSIST):
        import shutil
        shutil.rmtree(PERSIST)
    Chroma.from_documents(docs, embedding, persist_directory=PERSIST)
    print(f"索引已写入 {PERSIST}")
    print("下一步：python query.py '你的问题'")


if __name__ == "__main__":
    main()
