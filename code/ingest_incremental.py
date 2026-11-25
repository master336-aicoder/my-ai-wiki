"""增量索引：只重新嵌入内容发生变化的文本块，避免全量重建。

原理：为每个块计算「source::序号::内容」哈希，与上次保存的清单比对。
变化块写入 Chroma（按 chunk_id 先删后加），未变化块跳过。
"""
import hashlib
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

from ingest import CHUNKS_JSON, PERSIST, build_documents

load_dotenv()
STATE_FILE = os.environ.get("INDEX_STATE", "./index_state.json")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "bge-m3")


def content_hash(doc) -> str:
    raw = f"{doc.metadata['source']}::{doc.metadata['chunk_id']}::{doc.page_content}"
    return hashlib.sha256(raw.encode()).hexdigest()


def main():
    docs = build_documents()
    current = {d.metadata["chunk_id"]: content_hash(d) for d in docs}

    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, encoding="utf-8") as f:
            previous = json.load(f)
    else:
        previous = {}

    added = [cid for cid in current if cid not in previous]
    changed = [cid for cid in current if cid in previous and previous[cid] != current[cid]]
    removed = [cid for cid in previous if cid not in current]
    print(f"新增 {len(added)} / 变更 {len(changed)} / 删除 {len(removed)} 个块")

    if not (added or changed or removed):
        print("无变化，跳过索引更新。")
        return

    db = Chroma(persist_directory=PERSIST, embedding_function=OllamaEmbeddings(model=EMBED_MODEL))
    targets = set(added) | set(changed) | set(removed)

    # 先删除旧版本（含已删除的块）
    db.delete(ids=list(targets))
    # 再写入新增与变更的块
    to_add = [d for d in docs if d.metadata["chunk_id"] in (set(added) | set(changed))]
    if to_add:
        db.add_documents(to_add)

    # 同步纯文本语料清单，供 query.py 的 BM25 使用
    with open(CHUNKS_JSON, "w", encoding="utf-8") as f:
        json.dump(
            [{"id": d.metadata["chunk_id"], "text": d.page_content,
              "metadata": d.metadata} for d in docs],
            f, ensure_ascii=False, indent=2,
        )
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(current, f, ensure_ascii=False, indent=2)
    print("增量索引完成。")


if __name__ == "__main__":
    main()
