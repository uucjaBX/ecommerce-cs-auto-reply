# -*- coding: utf-8 -*-
"""离线演示：意图分流、标准回复与兜底转人工。"""
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from assistant import respond

CASES = [
    "这款商品的规格和保质期是多少？",
    "现在满减活动怎么算？",
    "什么时候发货呀，几天能到？",
    "快递把箱子压坏了，怎么赔付？",
    "你们老板是谁？",
]

if __name__ == "__main__":
    for msg in CASES:
        r = respond(msg)
        print("问：", msg)
        print("  意图：%s | 转人工：%s | 归因：%s" % (r["intent"], r["handoff"], r["reason"]))
        print("  答：", r["answer"])
        print()
