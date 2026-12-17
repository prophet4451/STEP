# STEP

一个只用 Python 标准库写成的运动记录小工具：记录每次运动，按时间/项目汇总，并估算消耗热量。

## 环境

- Python 3.10+（本机为 3.14.3）
- 无需安装任何第三方包

## 快速开始

所有命令都在项目根目录（`D:\STEP`）下执行：

```bash
python step.py add --type 跑步 --minutes 30 --km 5 --note 操场
python step.py add -t 力量 -m 40 -n 练腿
python step.py list --last 5
python step.py stats --days 7
python step.py stats
python step.py delete 2
```

参数说明：

| 命令 | 参数 |
|---|---|
| `add` | `-t/--type` 运动类型（必填，自由填写）；`-m/--minutes` 时长分钟（必填）；`-k/--km` 距离公里；`-d/--date` 日期 YYYY-MM-DD，默认今天；`-n/--note` 备注 |
| `list` | `-l/--last N` 只看最近 N 条（默认 10，0 表示全部） |
| `stats` | `-d/--days N` 只统计最近 N 天（默认全部） |
| `delete` | `index` 要删除的序号（`list` 最左列） |

数据保存在 `data/records.json`（不会提交到 Git）。

## 图形界面（GUI）

也可以不敲命令，直接打开桌面窗口：

```bash
python gui.py
```

窗口上方填写运动类型、时长、距离、日期、备注，点「添加记录」；中间表格显示所有记录；下方显示总次数/总时长/总距离/总热量；选中一行可以「删除所选」。数据与命令行版共用同一个 `data/records.json`。

## 文件结构

```
STEP/
├── step.py            # 命令行入口：参数解析 + 打印
├── gui.py             # 图形界面入口：tkinter 窗口
├── tracker.py         # 数据层：读写 JSON、增删、过滤、统计
├── calories.py        # 你的任务：热量估算模块（目前是骨架）
├── tests/
│   ├── test_tracker.py
│   └── test_calories.py
├── GUIDE.md           # 代码导读
└── data/records.json  # 运行时自动生成
```

## 你的任务：完成 calories.py

目前 `calories.py` 里的两个函数会抛出 `NotImplementedError`，所以：

- `add` / `list` 仍可正常使用，只是热量显示为“待实现”/“—”
- `stats` 仍可正常统计时长、距离、配速，只是不显示总热量
- `tests/test_calories.py` 目前会失败

实现 `met_for` 和 `estimate_calories`（协议写在 `calories.py` 开头），然后运行：

```bash
python -m unittest discover -s tests -v
```

全部测试通过就说明你的模块写对了。

## 测试

```bash
python -m unittest discover -s tests -v
```
