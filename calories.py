"""运动热量估算模块（待你手动完成）。

协议：step.py 和 tests/test_calories.py 都依赖下面两个函数的名字、参数和返回值，
实现时不要改函数签名。

1. met_for(activity: str) -> float
   - 去掉首尾空格并忽略大小写
   - 按 KEYWORD_METS 的顺序，返回第一个“关键词出现在 activity 中”的 MET 值
   - 一个都没匹配上时返回 DEFAULT_MET

2. estimate_calories(activity: str, minutes: float,
                     weight_kg: float = DEFAULT_WEIGHT_KG) -> int
   - 公式：kcal = MET × 体重(kg) × (分钟 / 60)
   - 返回四舍五入后的整数（提示：round() 后转 int）
   - minutes < 0 或 weight_kg <= 0 时 raise ValueError
"""
from __future__ import annotations

DEFAULT_WEIGHT_KG = 65.0

# 建议的关键词表（顺序有讲究：比如“快走”必须排在“走”前面）
KEYWORD_METS = [
    ("跑", 8.0),
    ("快走", 4.3),
    ("走", 3.5),
    ("骑行", 6.8),
    ("骑车", 6.8),
    ("游泳", 6.0),
    ("跳绳", 10.0),
    ("力量", 5.0),
    ("哑铃", 5.0),
    ("瑜伽", 2.5),
    ("篮球", 6.5),
    ("羽毛球", 5.5),
    ("爬", 7.0),
]
DEFAULT_MET = 4.0


def met_for(activity: str) -> float:
    activity = activity.strip().lower()
    for keyword, met in KEYWORD_METS:
        if keyword in activity:
            return met
    return DEFAULT_MET


def estimate_calories(activity: str, minutes: float,
                      weight_kg: float = DEFAULT_WEIGHT_KG) -> int:
    if minutes < 0:
        raise ValueError("分钟数不能为负数")
    if weight_kg <= 0:
        raise ValueError("体重必须大于零")
    met = met_for(activity)
    kcal = met * weight_kg * (minutes / 60)
    return int(round(kcal))

        
    
