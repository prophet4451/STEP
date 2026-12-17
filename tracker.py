"""STEP 数据层：负责记录的读取、保存、增删和统计。

这个文件不关心命令行怎么用，只处理数据本身。
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

# 数据文件位置：本文件所在目录 / data / records.json
DATA_FILE = Path(__file__).resolve().parent / "data" / "records.json"


def load_records(path: Path = DATA_FILE) -> list[dict]:
    """读取全部记录；文件不存在或内容为空时返回空列表。"""
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"数据文件损坏，无法解析：{path}") from exc
    if not isinstance(data, list):
        raise ValueError(f"数据文件格式错误（应是列表）：{path}")
    return data


def save_records(records: list[dict], path: Path = DATA_FILE) -> None:
    """把全部记录写回 JSON 文件；父目录不存在会自动创建。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(records, ensure_ascii=False, indent=2)
    path.write_text(text, encoding="utf-8")


def add_record(records: list[dict], *, day: str, type_: str, minutes: float,
               km: float | None = None, note: str = "") -> dict:
    """往 records 列表尾部追加一条记录，并返回它。"""
    record = {
        "date": day,
        "type": type_.strip(),
        "minutes": minutes,
        "km": km,
        "note": note.strip(),
    }
    records.append(record)
    return record


def delete_record(records: list[dict], index: int) -> dict:
    """删除第 index 条记录（从 1 开始数），返回被删掉的那条。"""
    if index < 1 or index > len(records):
        raise IndexError(f"序号 {index} 不存在（当前共 {len(records)} 条）")
    return records.pop(index - 1)


def filter_recent(records: list[dict], days: int | None,
                  today: date | None = None) -> list[dict]:
    """保留最近 days 天（含今天）的记录；days 为 None 表示不过滤。"""
    if days is None:
        return list(records)
    today = today or date.today()
    cutoff = today - timedelta(days=days - 1)
    result = []
    for record in records:
        try:
            record_day = date.fromisoformat(record["date"])
        except (KeyError, ValueError):
            continue  # 日期缺失或格式不对的记录直接跳过
        if cutoff <= record_day <= today:
            result.append(record)
    return result


def summarize(records: list[dict]) -> dict:
    """把一组记录汇总成总数和按项目分类的统计。"""
    total = {"count": 0, "minutes": 0.0, "km": 0.0}
    by_type: dict[str, dict] = {}
    for record in records:
        minutes = float(record.get("minutes", 0) or 0)
        km = float(record.get("km") or 0)
        activity = record.get("type") or "未分类"

        total["count"] += 1
        total["minutes"] += minutes
        total["km"] += km

        bucket = by_type.setdefault(
            activity, {"count": 0, "minutes": 0.0, "km": 0.0}
        )
        bucket["count"] += 1
        bucket["minutes"] += minutes
        bucket["km"] += km
    return {"total": total, "by_type": by_type}
