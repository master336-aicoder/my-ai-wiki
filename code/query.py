"""混合检索（BM25 + 向量）+ Rerank + 带引用生成。

用法：
    python query.py "向量检索为什么要用中文 embedding 模型？"
"""
import json
import os
from operator import itemgetter

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import ChatOllama, OllamaEmbeddings
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

load_dotenv()
PERSIST = os.environ.get("CHROMA_PERSIST_DIR", "./chroma_db")
CHUNKS_JSON = os.environ.get("CHUNKS_JSON", "./chunks.json")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "bge-m3")
LLM_MODEL = os.environ.get("LLM_MODEL", "qwen2.5:7b-instruct")
RERANK_MODEL = os.environ.get("RERANK_MODEL", "BAAI/bge-reranker-v2-m3")
K_RECALL = int(os.environ.get("TOP_K_RECALL", 20))
K_FINAL = int(os.environ.get("TOP_K_FINAL", 6))

# 生产环境建议把这些初始化为模块级全局，避免每次请求重复加载模型
embedding = OllamaEmbeddings(model=EMBED_MODEL)
db = Chroma(persist_directory=PERSIST, embedding_function=embedding)
llm = ChatOllama(model=LLM_MODEL, temperature=0)
reranker = CrossEncoder(RERANK_MODEL)

with open(CHUNKS_JSON, encoding="utf-8") as f:
    corpus = json.load(f)
# 中文按字符切分更稳（无空格分词）
bm25 = BM25Okapi([list(c["text"]) for c in corpus])


def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[str]:
    """倒数排名融合（Reciprocal Rank Fusion）：合并多路召回的排名。"""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return [doc_id for doc_id, _ in sorted(scores.items(), key=itemgetter(1), reverse=True)]


def recall(query: str) -> list[Document]:
    # 1. 向量语义检索
    vec_hits = db.similarity_search(query, k=K_RECALL)
    vec_ids = [d.metadata["chunk_id"] for d in vec_hits]

    # 2. BM25 关键词检索
    bm25_hits = bm25.get_top_n(list(query), corpus, n=K_RECALL)
    bm25_ids = [c["id"] for c in bm25_hits]

    # 3. RRF 融合
    fused_ids = rrf_fuse([vec_ids, bm25_ids])
    by_id = {c["id"]: c for c in corpus}
    return [
        Document(page_content=by_id[i]["text"], metadata=by_id[i]["metadata"])
        for i in fused_ids[:K_RECALL]
        if i in by_id
    ]


def rerank(query: str, candidates: list[Document]) -> list[Document]:
    pairs = [[query, d.page_content] for d in candidates]
    scores = reranker.predict(pairs)
    ranked = sorted(zip(candidates, scores), key=lambda x: x[1], reverse=True)
    return [doc for doc, _ in ranked[:K_FINAL]]


SYSTEM_PROMPT = """你是一个严谨的个人知识库助手。规则：
1. 只根据「参考资料」回答问题，不要使用资料之外的知识。
2. 每个结论后用 [编号] 标注来源。
3. 如果参考资料中没有答案，明确说「根据现有笔记无法回答」，不要编造。"""


def answer(query: str) -> tuple[str, list[Document]]:
    context_docs = rerank(query, recall(query))
    context = "\n\n".join(
        f"[{i + 1}] 来源：{d.metadata['source']}\n{d.page_content}"
        for i, d in enumerate(context_docs)
    )
    prompt = f"{SYSTEM_PROMPT}\n\n参考资料：\n{context}\n\n问题：{query}\n回答："
    result = llm.invoke(prompt).content
    return result, context_docs


if __name__ == "__main__":
    import sys

    q = sys.argv[1] if len(sys.argv) > 1 else "RAG 为什么需要重排？"
    ans, docs = answer(q)
    print("=" * 60)
    print(ans)
    print("=" * 60)
    print("引用来源：")
    for i, d in enumerate(docs, 1):
        print(f"  [{i}] {d.metadata['source']}")
