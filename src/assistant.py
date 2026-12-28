# -*- coding: utf-8 -*-
"""电商客服自动回复助手：意图识别 → 知识检索 → 标准回复 / 兜底转人工。"""
import json
import os
import re

KB_PATH = os.path.join(os.path.dirname(__file__), "knowledge_base.json")


def load_knowledge(path=KB_PATH):
    with io_open(path, encoding="utf-8") as f:
        return json.load(f)


def io_open(path, encoding="utf-8"):
    return open(path, "r", encoding=encoding)


def classify(message, kb):
    """按关键词命中度做轻量意图分流，生产环境可替换为大模型分类。"""
    scores = []
    tokens = set(re.findall(r"[\u4e00-\u9fff]{2,}|[a-zA-Z0-9]+", message))
    for item in kb:
        hits = [k for k in item["keywords"] if k and k.lower() in message.lower()]
        coverage = len(hits) / max(len(item["keywords"]), 1)
        score = len(hits) * 0.6 + coverage * 0.4
        if item.get("handoff_only"):
            score += 0.5  # 风险场景优先转人工
        if hits:
            scores.append((score, item, hits))
    scores.sort(key=lambda x: x[0], reverse=True)
    return scores[0] if scores else None


def respond(message, kb=None, threshold=0.55):
    """返回结构化应答结果，包含是否转人工与归因。"""
    kb = kb or load_knowledge()
    best = classify(message, kb)
    if not best:
        return {"hit": False, "intent": "未识别", "handoff": True,
                "reason": "无知识库命中", "answer": "已为您转接人工客服，请稍候。"}
    score, item, hits = best
    if item.get("handoff_only"):
        return {"hit": True, "intent": item["intent"], "handoff": True,
                "reason": "非标准场景，仅允许人工处理", "answer": "已为您转接人工客服，请稍候。",
                "kb_id": item["id"]}
    if score < threshold:
        return {"hit": True, "intent": item["intent"], "handoff": True,
                "reason": "置信度不足，兜底转人工", "answer": "已为您转接人工客服，请稍候。",
                "kb_id": item["id"], "score": round(score, 2)}
    return {"hit": True, "intent": item["intent"], "handoff": False,
            "reason": "命中标准问答", "answer": item["answer"],
            "kb_id": item["id"], "score": round(score, 2), "matched": hits}
