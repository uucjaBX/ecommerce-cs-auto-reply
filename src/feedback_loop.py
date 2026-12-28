# -*- coding: utf-8 -*-
"""知识运营闭环：咨询反馈 → 错答归因 → 知识补充 → 复核验证。"""
import argparse
import json

CAUSES = ["知识缺失", "口径过期", "意图误判", "边界越权", "表达不当"]

def record_feedback(log, session_id, question, issue, cause, kb_id=None):
    assert cause in CAUSES, "未知归因类型：" + cause
    item = {"session_id": session_id, "question": question, "issue": issue,
            "cause": cause, "kb_id": kb_id, "status": "待补充"}
    log.append(item)
    return item

def to_kb_backlog(log):
    return [{"kb_id": x["kb_id"], "cause": x["cause"], "question": x["question"],
             "action": "补充或修订知识条目" if x["cause"] in ("知识缺失", "口径过期")
                       else "调整提示词或转人工边界"}
            for x in log if x["status"] == "待补充"]

def verify(log, index, reviewer="运营复核"):
    if not (0 <= index < len(log)):
        raise IndexError("反馈记录不存在")
    log[index]["status"] = "已复核"
    log[index]["reviewer"] = reviewer
    return log[index]

def demo():
    log = []
    record_feedback(log, "S-101", "这款支持七天无理由吗？", "回复未覆盖退换规则", "知识缺失")
    record_feedback(log, "S-102", "满减和优惠券能叠加吗？", "引用了上月活动口径", "口径过期", "KB-002")
    record_feedback(log, "S-103", "破损怎么赔付？", "自动回复了物流时效", "边界越权", "KB-004")
    print("待补知识清单：")
    for b in to_kb_backlog(log):
        print("  - [%s] %s -> %s" % (b["cause"], b["question"], b["action"]))
    verify(log, 1)
    print("复核后状态：", [(x["session_id"], x["status"]) for x in log])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="客服知识运营闭环")
    ap.add_argument("--demo", action="store_true", help="运行离线演示")
    a = ap.parse_args()
    if a.demo:
        demo()
