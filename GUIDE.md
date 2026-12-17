# STEP 代码导读

按“程序怎么跑起来”的顺序读：`step.py` 是入口，`tracker.py` 是数据层，`calories.py` 是你要补的模块。

---

## 一、数据长什么样

每条记录是一个字典（dict），存在 `data/records.json` 里，整体是一个列表：

```json
[
  {
    "date": "2026-12-17",
    "type": "跑步",
    "minutes": 30.0,
    "km": 5.0,
    "note": "操场"
  }
]
```

为什么用 JSON：纯文本、人能读、`json` 是标准库。

---

## 二、tracker.py 逐块讲

### 1. 导入和常量

```python
from __future__ import annotations
import json
from datetime import date, timedelta
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "data" / "records.json"
```

- `from __future__ import annotations`：允许在旧版本 Python 里也用 `list[dict]`、`float | None` 这类新式类型标注。类型标注只是“注释”，运行时不检查。
- `import json`：标准库，负责 Python 对象 ↔ JSON 文本的互相转换。
- `date` 是“年月日”，`timedelta` 是“时间间隔”（比如 6 天）。
- `Path` 是路径对象，比字符串拼路径更安全。
- `__file__` 是当前文件路径；`.resolve()` 变成绝对路径；`.parent` 取所在文件夹；`/` 用来拼路径。这样不管你在哪个目录运行命令，数据都固定存在项目里的 `data/records.json`。

### 2. load_records：读文件

```python
def load_records(path: Path = DATA_FILE) -> list[dict]:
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
```

- 默认参数 `path=DATA_FILE`：正常调用不用传；测试时传临时文件，互不干扰。
- 文件不存在或内容为空 → 返回空列表，这是“第一次使用”的正常情况。
- `json.loads` 把字符串变成 Python 对象；格式坏了会抛 `JSONDecodeError`，我们捕获它，换成更好懂的中文 `ValueError` 再抛出。
- `isinstance(data, list)` 检查顶层是不是列表，防止有人手动把文件改成 `{}` 导致后面出错。

### 3. save_records：写文件

```python
def save_records(records: list[dict], path: Path = DATA_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(records, ensure_ascii=False, indent=2)
    path.write_text(text, encoding="utf-8")
```

- `path.parent.mkdir(parents=True, exist_ok=True)`：确保 `data/` 目录存在；已存在也不报错（`exist_ok=True`）。
- `json.dumps` 把 Python 对象变回 JSON 文本。`ensure_ascii=False` 让中文直接显示（否则变成 `\u8dd1` 这种），`indent=2` 让格式好看。
- `write_text` 整体覆盖写回；文件里永远是最新的完整列表。

### 4. add_record：追加一条

```python
def add_record(records, *, day, type_, minutes, km=None, note=""):
    record = {"date": day, "type": type_.strip(), "minutes": minutes, "km": km, "note": note.strip()}
    records.append(record)
    return record
```

- 参数里的 `*` 表示它后面的参数必须写名字传，避免 `add_record(records, "2026-12-17", ...)` 这种看晕的顺序传参。
- `type_` 带下划线是因为 `type` 是 Python 内置函数名，不想覆盖它。
- `.strip()` 去掉前后空格，防止 `" 跑步 "` 被当成另一种运动。
- `records.append(record)` 直接修改传入的列表（原地修改），再把它返回方便调用方使用。注意：这里**没有保存文件**，保存由调用方决定。

### 5. delete_record：按序号删

```python
def delete_record(records, index):
    if index < 1 or index > len(records):
        raise IndexError(f"序号 {index} 不存在（当前共 {len(records)} 条）")
    return records.pop(index - 1)
```

- 给用户看的序号从 1 开始，Python 列表下标从 0 开始，所以 `index - 1`。
- `pop(i)` 删除并返回被删元素。
- 越界时主动抛 `IndexError`，由 `step.py` 的 `main` 统一捕获并打印中文错误。

### 6. filter_recent：按天过滤

```python
def filter_recent(records, days, today=None):
    if days is None:
        return list(records)
    today = today or date.today()
    cutoff = today - timedelta(days=days - 1)
    result = []
    for record in records:
        try:
            record_day = date.fromisoformat(record["date"])
        except (KeyError, ValueError):
            continue
        if cutoff <= record_day <= today:
            result.append(record)
    return result
```

- `days=None` 表示全部；返回 `list(records)` 是复制一份，避免调用方改动原列表。
- “最近 7 天（含今天）”的起点是 今天 - 6 天，所以是 `days - 1`。
- `date.fromisoformat("2026-12-17")` 把字符串变成日期对象才能比较大小。
- `record["date"]` 缺失会抛 `KeyError`，格式不对会抛 `ValueError`，两种都 `continue` 跳过坏记录。
- `cutoff <= record_day <= today` 是 Python 的链式比较，等价于两个条件同时成立；未来日期不算进“最近几天”。
- `today` 参数默认 None，测试时传固定日期，结果就不受“今天”影响（这叫可测试性）。

### 7. summarize：汇总统计

```python
def summarize(records):
    total = {"count": 0, "minutes": 0.0, "km": 0.0}
    by_type = {}
    for record in records:
        minutes = float(record.get("minutes", 0) or 0)
        km = float(record.get("km") or 0)
        activity = record.get("type") or "未分类"
        ...
        bucket = by_type.setdefault(activity, {"count": 0, "minutes": 0.0, "km": 0.0})
        ...
    return {"total": total, "by_type": by_type}
```

- `record.get("km") or 0`：`km` 不存在或是 `None` 时用 0 代替；`or` 在这个场景专门用来兜底 None。
- `by_type` 是“运动名 → 统计小字典”的字典，类似小表格。
- `dict.setdefault(key, 默认值)`：key 不存在就插入默认值并返回它；已存在就返回已有的那一个。这样不用写“if 存在 else”。
- 返回结构：`{"total": {...}, "by_type": {...}}`。

---

## 三、step.py 逐块讲

### 1. 导入

```python
import argparse
import sys
from datetime import date
import tracker
from calories import DEFAULT_WEIGHT_KG, estimate_calories
```

- `argparse`：标准库，自动生成帮助、解析 `--type` 这类参数。
- `sys`：用于往 stderr 打印错误。
- `import tracker`：导入同目录的 `tracker.py`（模块名不带 .py）。
- 从 `calories.py` 只拿一个常量和一个函数。

### 2. safe_calories：优雅降级

```python
def safe_calories(record):
    try:
        return estimate_calories(record["type"], record["minutes"], DEFAULT_WEIGHT_KG)
    except NotImplementedError:
        return None
```

- 你的 `calories.py` 还没实现时会抛 `NotImplementedError`；这里捕获它返回 `None`。
- 调用方看到 `None` 就显示“待实现”/“—”。这样主程序在你不写的时候也能跑。

### 3. positive_float / iso_date：参数校验

```python
def positive_float(text):
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"不是数字：{text}") from None
    if value <= 0:
        raise argparse.ArgumentTypeError(f"必须大于 0：{text}")
    return value
```

- `argparse` 对每个参数先调用这里给的 `type` 函数，把字符串转成 Python 值。
- 转换失败时抛 `ArgumentTypeError`，argparse 会优雅地打印错误和用法，而不是崩掉。
- `from None` 隐藏原始异常链，报错更干净。
- `iso_date` 用 `date.fromisoformat` 验证是不是合法日期，通过后仍返回字符串（存 JSON 方便）。

### 4. fmt_num / format_pace：只为好看

```python
def fmt_num(value):
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.1f}".rstrip("0").rstrip(".")
```

- 30.0 显示成 30，7.5 显示成 7.5。
- `format_pace`：总秒数 = 分钟×60÷公里；`//` 取整分钟，`%` 取余秒数，再拼成 `7'30"/km`。秒数四舍五入到 60 时手动进位。

### 5. 四个 cmd_* 函数

每个命令的结构都一样：**加载 → 处理 → 保存 → 打印**。

- `cmd_add`：`load_records()` → `add_record(...)` → `save_records(records)` → 打印新记录（含热量估算）。add_record 只改内存列表，所以这里必须 save。
- `cmd_list`：算出起点 `start`，`enumerate(records[start:], start=start + 1)` 让显示的 `#序号` 仍然是**整体序号**（这样 delete 用这个号才删得对）。`record.get(...)` 用默认值兜底老记录缺字段的情况。
- `cmd_stats`：先校验 `--days` → `filter_recent` 取时间范围内记录 → `summarize` 汇总 → 打印总计/配速/热量/按项目。`all(k is not None for k in kcal_list)` 检查是否每条都能算热量，能算就求和。
- `cmd_delete`：`delete_record` 得到被删记录 → `save_records` → 打印删了啥。

### 6. build_parser：注册命令行

```python
sub = parser.add_subparsers(dest="command", required=True)
p_add = sub.add_parser("add", ...)
p_add.add_argument("-t", "--type", required=True, ...)
p_add.set_defaults(func=cmd_add)
```

- `add_subparsers` 创建子命令，`required=True` 强制必须写 `add/list/stats/delete` 之一。
- `add_argument("-t", "--type", ...)`：`-t` 是短写，`--type` 是长写；`dest="type"` 自动取长选项名，所以后面用 `args.type`。
- `required=True` 必须提供；`type=positive_float` 自动校验并转换；`default=...` 不写时的默认值。
- `set_defaults(func=cmd_add)` 把函数塞进解析结果：选了这个子命令，`args.func` 就是对应处理函数。这是“数据驱动分发”，避免写一长串 if/elif。

### 7. main 和程序入口

```python
def main(argv=None):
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
```

- `parse_args(argv)`：argv 默认 None 时读命令行；测试时可传列表。
- `args.func(args)`：执行对应命令函数。
- 捕获 `ValueError` / `IndexError` 统一打印“错误：...”，退出码 1；正常退出码 0。
- `if __name__ == "__main__"`：只有直接运行 `python step.py` 时才执行，被 import 时不执行。
- `raise SystemExit(main())`：把返回值作为进程退出码。

---

## 四、你来写的 calories.py

文件里已给出函数签名、关键词表和两条 TODO 注释。要点：

1. `met_for`：`activity.strip().lower()` 后遍历 `KEYWORD_METS`，`if keyword in activity` 就 `return met`；循环结束 `return DEFAULT_MET`。
2. `estimate_calories`：先检查 `minutes < 0` 或 `weight_kg <= 0` 抛 `ValueError`；然后 `met = met_for(activity)`，`kcal = met * weight_kg * (minutes / 60)`，最后 `return int(round(kcal))`。
3. 验证：`python -m unittest discover -s tests -v`，直到 8 个测试全绿。

注意 `KEYWORD_METS` 的顺序：“快走”必须排在“走”前面，否则“快走”会先被“走”匹配走。
