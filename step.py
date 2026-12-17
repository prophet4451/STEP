"""STEP 命令行入口：解析命令，调用 tracker，打印结果。

用法示例：
    python step.py add --type 跑步 --minutes 30 --km 5 --note 操场
    python step.py list --last 5
    python step.py stats --days 7
    python step.py delete 2
"""
from __future__ import annotations

import argparse
import sys
from datetime import date

import tracker
from calories import DEFAULT_WEIGHT_KG, estimate_calories


def safe_calories(record: dict) -> int | None:
    """调用 calories 模块估算热量；没实现时返回 None，不影响其他功能。"""
    try:
        return estimate_calories(record["type"], record["minutes"], DEFAULT_WEIGHT_KG)
    except NotImplementedError:
        return None


def positive_float(text: str) -> float:
    """给 argparse 用的类型转换：必须是大于 0 的数字。"""
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"不是数字：{text}") from None
    if value <= 0:
        raise argparse.ArgumentTypeError(f"必须大于 0：{text}")
    return value


def iso_date(text: str) -> str:
    """校验日期格式是否为 YYYY-MM-DD，通过后原样返回字符串。"""
    try:
        date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"日期格式应为 YYYY-MM-DD：{text}") from None
    return text


def fmt_num(value: float) -> str:
    """让数字显示更干净：30.0 -> 30，7.5 -> 7.5。"""
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.1f}".rstrip("0").rstrip(".")


def format_pace(minutes: float, km: float) -> str:
    """把 总分钟/总公里 换算成配速，例如 7'30"/km。"""
    total_seconds = minutes * 60 / km
    minutes_part = int(total_seconds // 60)
    seconds_part = int(round(total_seconds % 60))
    if seconds_part == 60:  # 四舍五入进位
        minutes_part += 1
        seconds_part = 0
    return f"{minutes_part}'{seconds_part:02d}\"/km"


def cmd_add(args: argparse.Namespace) -> None:
    records = tracker.load_records()
    record = tracker.add_record(
        records,
        day=args.date,
        type_=args.type,
        minutes=args.minutes,
        km=args.km,
        note=args.note,
    )
    tracker.save_records(records)
    kcal = safe_calories(record)
    km_text = f"{fmt_num(args.km)} km" if args.km is not None else "—"
    kcal_text = f"{kcal} kcal" if kcal is not None else "待 calories.py 实现"
    print(
        f"已记录 #{len(records)}：{record['date']} {record['type']} "
        f"{fmt_num(record['minutes'])} 分钟 | {km_text} | {kcal_text}"
    )


def cmd_list(args: argparse.Namespace) -> None:
    records = tracker.load_records()
    if not records:
        print("还没有记录，先试试：python step.py add --type 跑步 --minutes 30")
        return
    start = 0
    if args.last is not None and args.last > 0:
        start = max(0, len(records) - args.last)
    for index, record in enumerate(records[start:], start=start + 1):
        km = record.get("km")
        km_text = f"{fmt_num(km)} km" if km else "—"
        kcal = safe_calories(record)
        kcal_text = f"{kcal} kcal" if kcal is not None else "—"
        note = record.get("note") or ""
        line = (
            f"#{index} | {record.get('date', '?')} | {record.get('type', '?')} | "
            f"{fmt_num(record.get('minutes', 0))} 分钟 | {km_text} | {kcal_text}"
        )
        if note:
            line += f" | {note}"
        print(line)


def cmd_stats(args: argparse.Namespace) -> None:
    if args.days is not None and args.days < 1:
        raise ValueError("--days 必须大于等于 1")
    records = tracker.load_records()
    selected = tracker.filter_recent(records, args.days)
    if not selected:
        print("这个时间范围内没有记录。")
        return
    summary = tracker.summarize(selected)
    total = summary["total"]
    title = f"近 {args.days} 天" if args.days is not None else "全部"
    print(
        f"{title}：共 {total['count']} 次 | {fmt_num(total['minutes'])} 分钟 | "
        f"{fmt_num(total['km'])} km"
    )
    if total["km"] > 0:
        print(f"平均配速：{format_pace(total['minutes'], total['km'])}")

    kcal_list = [safe_calories(r) for r in selected]
    if all(k is not None for k in kcal_list):
        print(f"总热量（估算）：{sum(kcal_list)} kcal")
    else:
        print("总热量：待 calories.py 实现后显示")

    print("按项目：")
    for activity, bucket in summary["by_type"].items():
        line = (
            f"  {activity}：{bucket['count']} 次 | "
            f"{fmt_num(bucket['minutes'])} 分钟 | {fmt_num(bucket['km'])} km"
        )
        if bucket["km"] > 0:
            line += f" | 配速 {format_pace(bucket['minutes'], bucket['km'])}"
        print(line)


def cmd_delete(args: argparse.Namespace) -> None:
    records = tracker.load_records()
    removed = tracker.delete_record(records, args.index)
    tracker.save_records(records)
    print(
        f"已删除 #{args.index}：{removed.get('date')} {removed.get('type')} "
        f"{fmt_num(removed.get('minutes', 0))} 分钟"
    )


def build_parser() -> argparse.ArgumentParser:
    """创建命令行解析器，并注册四个子命令。"""
    parser = argparse.ArgumentParser(
        prog="step.py", description="STEP - 简单好用的运动记录工具"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="添加一条运动记录")
    p_add.add_argument("-t", "--type", required=True, help="运动类型，可自由填写")
    p_add.add_argument("-m", "--minutes", required=True, type=positive_float,
                       help="时长（分钟）")
    p_add.add_argument("-k", "--km", type=positive_float, default=None,
                       help="距离（公里，可选）")
    p_add.add_argument("-d", "--date", type=iso_date,
                       default=date.today().isoformat(),
                       help="日期 YYYY-MM-DD，默认今天")
    p_add.add_argument("-n", "--note", default="", help="备注（可选）")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="查看记录")
    p_list.add_argument("-l", "--last", type=int, default=10,
                        help="只看最近 N 条，默认 10；0 表示全部")
    p_list.set_defaults(func=cmd_list)

    p_stats = sub.add_parser("stats", help="统计汇总")
    p_stats.add_argument("-d", "--days", type=int, default=None,
                         help="只统计最近 N 天，默认全部")
    p_stats.set_defaults(func=cmd_stats)

    p_delete = sub.add_parser("delete", help="删除一条记录")
    p_delete.add_argument("index", type=int, help="要删除的序号（用 list 查看）")
    p_delete.set_defaults(func=cmd_delete)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
    except (ValueError, IndexError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
