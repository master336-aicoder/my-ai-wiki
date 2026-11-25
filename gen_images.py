# -*- coding: utf-8 -*-
"""生成《个人知识库技术方案》博客配图（浅色主题，中文）。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
import numpy as np
import os

# ---------- 字体 ----------
from matplotlib import font_manager
font_manager.fontManager.addfont("C:/Windows/Fonts/msyh.ttc")
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

# ---------- 配色（浅色主题） ----------
TEXT   = "#1f2d3d"
SUB    = "#5a6b7c"
BLUE   = ("#e8f1fb", "#4a86c8")
GREEN  = ("#e7f5ec", "#4a9d6a")
PURPLE = ("#f0eafa", "#8a6bc4")
ORANGE = ("#fff0e0", "#e0923c")
GRAY   = ("#f0f3f6", "#9aa8b5")
RED    = ("#fdeaea", "#d46868")
CYAN   = ("#e4f5f5", "#3a9c9c")

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
os.makedirs(OUT, exist_ok=True)


def setup(title, subtitle=None, figsize=(12, 7)):
    fig, ax = plt.subplots(figsize=figsize, dpi=180)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.text(50, 96, title, ha="center", va="center", fontsize=19,
            color=TEXT, fontweight="bold")
    if subtitle:
        ax.text(50, 91, subtitle, ha="center", va="center", fontsize=10.5, color=SUB)
    return fig, ax


def box(ax, x, y, w, h, text, style=GRAY, fs=10.5, bold=False, color=None, pad=0.7):
    fc, ec = style
    p = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                       boxstyle=f"round,pad={pad},rounding_size=1.8",
                       linewidth=1.4, edgecolor=ec, facecolor=fc, zorder=2)
    ax.add_patch(p)
    ax.text(x, y, text, ha="center", va="center", fontsize=fs,
            color=color or TEXT, fontweight="bold" if bold else "normal",
            linespacing=1.5, zorder=3)
    return p


def arrow(ax, x1, y1, x2, y2, color="#7f8c99", lw=1.6, style="-|>", rad=0, fs=0, txt=None):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                        mutation_scale=13, linewidth=lw, color=color,
                        connectionstyle=f"arc3,rad={rad}", zorder=1)
    ax.add_patch(a)
    if txt:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.5, txt, ha="center",
                va="center", fontsize=9, color=color)


def label(ax, x, y, text, fs=9.5, color=SUB, ha="center"):
    ax.text(x, y, text, ha=ha, va="center", fontsize=fs, color=color)


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=180, facecolor="white")
    plt.close(fig)
    print("saved:", path)


# ============================================================
# 图 1：三层架构演进
# ============================================================
def fig1():
    fig, ax = setup("个人知识库的三层演进路线",
                    "从「存得下」到「找得到」再到「用得上」，每一层都建立在前一层之上")
    layers = [
        (20, GREEN,  "L1  本地优先层",
         ["Obsidian", "Markdown", "Git 同步"],
         "数据主权 · 双向链接 · 离线可用"),
        (48, BLUE,   "L2  自动化协同层",
         ["插件生态", "Web Clipper", "模板 / 元数据"],
         "降低记录摩擦 · 结构化沉淀"),
        (76, PURPLE, "L3  智能检索层",
         ["Embedding", "向量数据库", "Rerank + LLM"],
         "语义问答 · 知识挖掘"),
    ]
    for y, st, title, tags, ability in layers:
        box(ax, 36, y, 58, 19, "", st, fs=1)
        ax.text(10, y + 3.2, title, ha="left", va="center", fontsize=13,
                color=TEXT, fontweight="bold")
        ax.text(10, y - 3.8, ability, ha="left", va="center", fontsize=9.8, color=SUB)
        for i, t in enumerate(tags):
            box(ax, 47 + i * 15, y, 13, 8.5, t, GRAY, fs=9.8)
    arrow(ax, 66, 30, 66, 38, "#8a6bc4", lw=2)
    arrow(ax, 66, 58, 66, 66, "#8a6bc4", lw=2)
    # 右侧能力递增轴
    ax.annotate("", xy=(94, 88), xytext=(94, 12),
                arrowprops=dict(arrowstyle="-|>", color="#b0bcc8", lw=1.6))
    ax.text(94, 90, "能力与复杂度 ↑", ha="center", va="center", fontsize=9.5, color=SUB)
    label(ax, 92, 50, "能力递增", fs=9, color="#9aa8b5")
    save(fig, "01-三层架构演进.png")


# ============================================================
# 图 2：L1 本地优先知识库架构
# ============================================================
def fig2():
    fig, ax = setup("L1 本地优先知识库架构： data 是你的，不是软件的",
                    "核心原则：纯文本落盘、本地优先、同步与备份解耦")
    box(ax, 50, 50, 30, 22, "Obsidian\n本地编辑器\n\n解析 [[双向链接]]\n渲染图谱 / Canvas",
        BLUE, fs=10.2, bold=True)
    # 左侧数据层
    box(ax, 15, 66, 25, 20, "Markdown 笔记库\n\n· 笔记 / 附件\n· YAML 元数据\n· 纯文本 · 可 grep",
        GREEN, fs=10)
    box(ax, 15, 36, 25, 20, "Local-first 存储\n\n· 文件夹即笔记本\n· 离线全程可用\n· 无厂商锁定",
        GREEN, fs=10)
    arrow(ax, 30, 62, 38, 56, "#4a9d6a")
    arrow(ax, 30, 40, 38, 45, "#4a9d6a")
    # 右上 图谱
    box(ax, 84, 68, 25, 20, "知识图谱 / 反链\n\n文件间链接\n→ 有向图\n→ 全局视图",
        PURPLE, fs=10)
    arrow(ax, 64, 56, 72, 64, "#8a6bc4")
    # 右下 同步
    box(ax, 84, 34, 25, 24, "多端同步层\n\nGit（GitHub/Gitee）\n或 官方 Sync / 网盘\n\n版本历史 + 冲突可控",
        ORANGE, fs=10)
    arrow(ax, 64, 45, 72, 40, "#e0923c")
    # 底部备份
    box(ax, 50, 12, 56, 11, "兜底：3-2-1 备份  ·  本地副本 + 异地 Git 远端 + 定期归档快照",
        GRAY, fs=10)
    arrow(ax, 50, 40, 50, 18, "#9aa8b5", style="-|>")
    save(fig, "02-本地优先知识库架构.png")


# ============================================================
# 图 3：双向链接与知识图谱原理
# ============================================================
def fig3():
    fig, ax = setup("双向链接如何「长」出知识网络",
                    "写 [[链接]] 时，正向引用与反向链接（backlink）同时建立")
    # 左：三张笔记
    box(ax, 20, 70, 30, 17, "笔记 A\n...提到 [[B]] ...", GREEN, fs=10.5)
    box(ax, 20, 44, 30, 17, "笔记 B\n...提到 [[C]] ...", BLUE, fs=10.5)
    box(ax, 20, 18, 30, 17, "笔记 C\n...提到 [[A]] ...", PURPLE, fs=10.5)
    arrow(ax, 20, 61, 20, 53, "#7f8c99")
    arrow(ax, 20, 35, 20, 27, "#7f8c99")
    label(ax, 20, 84, "① 写作时插入 [[链接]]", fs=10, color=SUB)
    # 中：解析过程
    arrow(ax, 38, 50, 56, 50, "#7f8c99", lw=2)
    box(ax, 57, 50, 22, 26, "解析引擎\n\n扫描 [[...]]\n建立索引\n生成反向链接表",
        ORANGE, fs=10)
    label(ax, 57, 68, "② 解析与建索引", fs=10, color=SUB)
    # 右：图谱
    arrow(ax, 69, 50, 75, 50, "#7f8c99", lw=2)
    label(ax, 87, 84, "③ 渲染为图谱", fs=10, color=SUB)
    # 画三角图谱（收紧坐标，避免出界）
    nodes = [(87, 68, GREEN, "A"), (77, 36, BLUE, "B"), (96, 36, PURPLE, "C")]
    for (x1, y1, _, n1) in nodes:
        for (x2, y2, _, n2) in nodes:
            if n1 < n2:
                arrow(ax, x1, y1, x2, y2, "#b0bcc8", lw=1.3, style="-")
    for (x, y, st, n) in nodes:
        fc, ec = st
        ax.add_patch(Circle((x, y), 4.5, fc=fc, ec=ec, lw=2, zorder=4))
        ax.text(x, y, n, ha="center", va="center", fontsize=11,
                color=TEXT, fontweight="bold", zorder=5)
    label(ax, 87, 20, "每个节点 = 一篇笔记\n每条边 = 一次引用", fs=9.5, color=SUB)
    save(fig, "03-双向链接与知识图谱.png")


# ============================================================
# 图 4：知识管理工作流闭环
# ============================================================
def fig4():
    fig, ax = setup("知识管理闭环：捕获 → 整理 → 沉淀 → 输出",
                    "工具服务于流程；流程的关键是自己写出来的「输出」")
    stages = [
        (22, 50, GREEN, "① 捕获", "Inbox 速记\nWeb Clipper\n语音 / 剪贴", "降低记录摩擦"),
        (50, 72, BLUE,  "② 整理", "日/周复盘\n加链接 · 打标签\n去重归并", "Daily / Weekly Notes"),
        (78, 50, PURPLE,"③ 沉淀", "永久笔记\nMOC 目录页\nDataview 聚合", "形成结构化知识网"),
        (50, 28, ORANGE,"④ 输出", "文章 / 分享\n项目交付\n反向校验认知", "以输出驱动输入"),
    ]
    for x, y, st, title, detail, tag in stages:
        box(ax, x, y, 26, 21, "", st, fs=1)
        ax.text(x, y + 5.5, title, ha="center", va="center", fontsize=13,
                color=TEXT, fontweight="bold")
        ax.text(x, y - 0.5, detail, ha="center", va="center", fontsize=9.6,
                color=TEXT, linespacing=1.5)
        ax.text(x, y - 7.5, tag, ha="center", va="center", fontsize=8.6, color=SUB)
    # 环形箭头
    arrow(ax, 36, 58, 44, 66, "#7f8c99", rad=0.1)
    arrow(ax, 64, 66, 72, 58, "#7f8c99", rad=-0.1)
    arrow(ax, 72, 42, 64, 34, "#7f8c99", rad=-0.1)
    arrow(ax, 36, 34, 28, 42, "#7f8c99", rad=0.1)
    label(ax, 50, 5, "每次输出，都会暴露认知缺口 → 触发新一轮捕获", fs=10, color=SUB)
    save(fig, "04-知识管理工作流.png")


# ============================================================
# 图 5：RAG 系统架构（离线索引 + 在线查询）
# ============================================================
def fig5():
    fig, ax = setup("RAG 智能知识库：离线索引 + 在线查询双链路",
                    "向量库是两条链路的交汇点；知识以「外挂」方式被模型按需读取")
    # ===== 上半：离线索引 =====
    ax.text(8, 86, "离线索引链路（Indexing）", ha="left", va="center",
            fontsize=11.5, color="#4a86c8", fontweight="bold")
    off = [
        (15, "Markdown\n文档库", GREEN),
        (36, "解析 / 清洗\n去噪 · 元数据", GRAY),
        (57, "分块 Chunking\n500-800 tok\n15% overlap", BLUE),
        (80, "Embedding\nbge-m3\n1024 维", PURPLE),
    ]
    for x, t, st in off:
        box(ax, x, 72, 19, 18, t, st, fs=9.6)
    for a, b in [(25, 26), (46, 47), (67, 70)]:
        arrow(ax, a, 72, b, 72, "#7f8c99")
    # 向量库（中心交汇）
    box(ax, 88, 50, 21, 18, "向量数据库\nChroma / Qdrant\n\n文本 + 向量 + 元数据", ORANGE, fs=9.8, bold=True)
    arrow(ax, 90, 63, 88, 59, "#e0923c")
    # ===== 下半：在线查询 =====
    ax.text(8, 43, "在线查询链路（Query）", ha="left", va="center",
            fontsize=11.5, color="#d46868", fontweight="bold")
    on = [
        (14, "用户提问", RED),
        (32, "Query\nEmbedding", PURPLE),
        (53, "混合检索\nBM25 + 向量\nTop 20", BLUE),
        (73, "Rerank\n精排 Top 4-6", ORANGE),
        (91, "LLM\nOllama\n带引用答案", GREEN),
    ]
    for x, t, st in on:
        box(ax, x, 28, 17, 17, t, st, fs=9.4)
    for a, b in [(23, 23.5), (41, 44.5), (62, 64.5), (82, 82.5)]:
        arrow(ax, a, 28, b, 28, "#7f8c99")
    # 向量库 → 检索
    arrow(ax, 88, 41, 60, 36, "#e0923c", rad=0.15)
    label(ax, 50, 10, "关键：检索质量决定答案上限；分块与重排比「换更大的模型」更划算",
          fs=10.5, color=SUB)
    save(fig, "05-RAG系统架构.png")


# ============================================================
# 图 6：向量检索原理
# ============================================================
def fig6():
    fig, ax = setup("语义检索原理：把文本映射到向量空间",
                    "意思相近的文本，在向量空间里的距离也相近")
    # 左：文本 → 向量
    box(ax, 17, 68, 28, 16, "「Git 自动同步\n怎么配置？」", BLUE, fs=10.5)
    arrow(ax, 31, 68, 44, 68, "#7f8c99")
    box(ax, 57, 68, 30, 16, "Embedding 模型\nbge-m3", PURPLE, fs=10.5)
    arrow(ax, 72, 68, 84, 68, "#7f8c99")
    box(ax, 90, 68, 18, 16, "向量 v\n[0.21,\n-0.33, ...]", GREEN, fs=9.6)
    label(ax, 50, 82, "① 文本向量化", fs=10.5, color=SUB)
    # 中：散点空间
    ax.add_patch(FancyBboxPatch((6, 12), 52, 47,
                 boxstyle="round,pad=0.5,rounding_size=2",
                 fc="#fbfcfe", ec="#c9d4de", lw=1.2, zorder=0))
    label(ax, 32, 56, "② 向量空间中的邻近关系", fs=10.5, color=SUB)
    np.random.seed(7)
    q = np.array([32, 36])
    # 相关文档（绿）
    near = [(35, 39), (29, 34), (37, 32), (27, 40)]
    # 无关文档（灰）
    far = [(14, 20), (48, 18), (52, 50), (12, 52), (20, 25), (45, 42)]
    for (x, y) in far:
        ax.add_patch(Circle((x, y), 2.2, fc="#dde4eb", ec="#b8c4d0", lw=1, zorder=2))
    for (x, y) in near:
        ax.add_patch(Circle((x, y), 3.0, fc="#a8dfbe", ec="#4a9d6a", lw=1.5, zorder=3))
        arrow(ax, q[0], q[1], x, y, "#4a9d6a", lw=1.1, style="-", rad=0)
    ax.add_patch(Circle(q, 4.2, fc="#f4b8b8", ec="#d46868", lw=2, zorder=5))
    ax.text(q[0], q[1], "Q", ha="center", va="center", fontsize=11,
            color=TEXT, fontweight="bold", zorder=6)
    label(ax, 32, 14, "Q = 查询向量    绿点 = 高相关文档", fs=9, color=SUB)
    # 右：相似度
    box(ax, 80, 46, 34, 27, "③ 为什么用余弦相似度？\n\ncos(θ) = (A·B) / (|A||B|)\n\n只比方向、不比长度\n值越接近 1 → 越相似 → 取 Top-K",
        ORANGE, fs=9.8, bold=False)
    save(fig, "06-向量检索原理.png")


# ============================================================
# 图 7：混合检索 + Rerank
# ============================================================
def fig7():
    fig, ax = setup("混合检索 + 重排：先提高召回，再提高精度",
                    "Rerank 是整条链路里性价比最高的一次质量升级")
    box(ax, 50, 83, 26, 10, "用户查询 Query", RED, fs=11, bold=True)
    arrow(ax, 42, 78, 30, 74, "#7f8c99")
    arrow(ax, 58, 78, 70, 74, "#7f8c99")
    # 两路召回
    box(ax, 28, 68, 34, 15, "BM25 关键词检索\n\n精确匹配术语 / 专有名词\n擅长：代码、参数、人名", BLUE, fs=9.8)
    box(ax, 72, 68, 34, 15, "Dense 向量检索\n\n语义相近，能理解同义表述\n擅长：概念、描述性问题", PURPLE, fs=9.8)
    arrow(ax, 40, 60, 47, 54, "#7f8c99")
    arrow(ax, 60, 60, 53, 54, "#7f8c99")
    # RRF 融合
    box(ax, 50, 48, 44, 13, "RRF 融合去重  →  候选集 Top 20\n（两路结果按排名加权合并）", GRAY, fs=10)
    arrow(ax, 50, 41, 50, 35, "#7f8c99", lw=2)
    # Rerank
    box(ax, 50, 29, 44, 12, "Cross-Encoder Rerank（bge-reranker-v2-m3）\n逐对精排，保留最相关的 4-6 块", ORANGE, fs=10, bold=True)
    arrow(ax, 50, 23, 50, 17, "#7f8c99", lw=2)
    box(ax, 50, 11, 44, 10, "拼入 Prompt → LLM → 带引用的答案", GREEN, fs=10.5, bold=True)
    label(ax, 14, 30, "召回阶段\n求「全」", fs=9.5, color=SUB)
    label(ax, 86, 30, "精排阶段\n求「准」", fs=9.5, color=SUB)
    save(fig, "07-混合检索与重排.png")


# ============================================================
# 图 8：技术选型决策树
# ============================================================
def fig8():
    fig, ax = setup("技术选型决策树：先问自己，再选工具",
                    "没有最好的工具，只有匹配你工作流的组合")
    box(ax, 50, 84, 40, 11, "你的核心诉求是什么？", RED, fs=12, bold=True)
    qs = [
        (14, "团队协作 /\n多人编辑", BLUE, ["Notion（云端开箱即用）", "AppFlowy（开源可自托管）"]),
        (38, "个人深度思考\n数据完全自有", GREEN, ["Obsidian + Markdown", "Git / 网盘多端同步"]),
        (62, "大纲式 / 日记\n开源轻量", CYAN, ["Logseq（AGPL-3.0）", "本地文件 + Git"]),
        (86, "让 AI 问答\n我的笔记", PURPLE, ["按规模分级 ↓", "见下方分支"]),
    ]
    for x, q, st, ans in qs:
        arrow(ax, 50, 78, x, 74, "#b0bcc8", rad=0)
        box(ax, x, 68, 21, 13, q, st, fs=9.6, bold=True)
        box(ax, x, 52, 23, 14, "\n".join(ans), st, fs=9.4)
        arrow(ax, x, 61, x, 59, "#b0bcc8")
    # AI 分支
    arrow(ax, 86, 45, 70, 36, "#8a6bc4", rad=0)
    arrow(ax, 86, 45, 90, 36, "#8a6bc4", rad=0)
    box(ax, 66, 30, 27, 12, "< 500 篇：长上下文直接喂\n（LLM Wiki，先别上向量库）", GREEN, fs=9.2)
    box(ax, 90, 30, 19, 12, "> 1000 篇：上 RAG\nLlamaIndex\nbge-m3 + Qdrant", PURPLE, fs=8.8)
    box(ax, 50, 10, 78, 11,
        "通用底座：无论选哪条路，都用 Markdown 存原文 —— 十年后任何编辑器都能打开",
        GRAY, fs=10.5, bold=True)
    save(fig, "08-技术选型决策树.png")


if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4(); fig5(); fig6(); fig7(); fig8()
    print("ALL DONE")
