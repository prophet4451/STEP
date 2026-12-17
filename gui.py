"""STEP 图形界面：用 tkinter 写的桌面窗口。

启动方式：
    python gui.py

界面只负责“收集输入”和“显示结果”，读写数据、统计仍然调用 tracker.py 和 calories.py。
"""
from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

import tracker
from calories import DEFAULT_WEIGHT_KG, estimate_calories


class StepApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("STEP - 运动记录")
        self.root.geometry("860x540")

        self._build_form()
        self._build_table()
        self._build_bottom()
        self.refresh()

    # ---------- 界面搭建 ----------

    def _build_form(self) -> None:
        form = ttk.LabelFrame(self.root, text="添加记录", padding=10)
        form.pack(fill="x", padx=12, pady=(12, 6))

        ttk.Label(form, text="运动类型").grid(row=0, column=0, padx=(0, 4), pady=4, sticky="w")
        self.type_entry = ttk.Entry(form, width=14)
        self.type_entry.grid(row=0, column=1, padx=(0, 10), pady=4)

        ttk.Label(form, text="时长(分钟)").grid(row=0, column=2, padx=(0, 4), pady=4, sticky="w")
        self.minutes_entry = ttk.Entry(form, width=8)
        self.minutes_entry.grid(row=0, column=3, padx=(0, 10), pady=4)

        ttk.Label(form, text="距离(km)").grid(row=0, column=4, padx=(0, 4), pady=4, sticky="w")
        self.km_entry = ttk.Entry(form, width=8)
        self.km_entry.grid(row=0, column=5, padx=(0, 10), pady=4)

        ttk.Label(form, text="日期").grid(row=1, column=0, padx=(0, 4), pady=4, sticky="w")
        self.date_entry = ttk.Entry(form, width=14)
        self.date_entry.insert(0, date.today().isoformat())
        self.date_entry.grid(row=1, column=1, padx=(0, 10), pady=4)

        ttk.Label(form, text="备注").grid(row=1, column=2, padx=(0, 4), pady=4, sticky="w")
        self.note_entry = ttk.Entry(form, width=30)
        self.note_entry.grid(row=1, column=3, columnspan=3, padx=(0, 10), pady=4, sticky="we")

        ttk.Button(form, text="添加记录", command=self.on_add).grid(
            row=1, column=6, padx=(10, 0), pady=4, sticky="e"
        )

    def _build_table(self) -> None:
        table_frame = ttk.Frame(self.root, padding=(12, 6))
        table_frame.pack(fill="both", expand=True)

        columns = ("index", "date", "type", "minutes", "km", "kcal", "note")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )
        headings = {
            "index": ("#", 40),
            "date": ("日期", 100),
            "type": ("类型", 100),
            "minutes": ("分钟", 60),
            "km": ("公里", 60),
            "kcal": ("热量(kcal)", 80),
            "note": ("备注", 200),
        }
        for column, (text, width) in headings.items():
            self.tree.heading(column, text=text)
            self.tree.column(column, width=width, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _build_bottom(self) -> None:
        bottom = ttk.Frame(self.root, padding=(12, 6, 12, 12))
        bottom.pack(fill="x")

        self.stats_label = ttk.Label(bottom, text="")
        self.stats_label.pack(side="left")

        ttk.Button(bottom, text="刷新", command=self.refresh).pack(side="right")
        ttk.Button(bottom, text="删除所选", command=self.on_delete).pack(
            side="right", padx=(0, 8)
        )

    # ---------- 数据逻辑 ----------

    def _read_form(self) -> dict | None:
        """读取并校验表单；不合法就弹窗提示并返回 None。"""
        activity = self.type_entry.get().strip()
        if not activity:
            messagebox.showerror("输入有误", "运动类型不能为空")
            return None

        try:
            minutes = float(self.minutes_entry.get().strip())
        except ValueError:
            messagebox.showerror("输入有误", "时长必须是数字")
            return None
        if minutes <= 0:
            messagebox.showerror("输入有误", "时长必须大于 0")
            return None

        km_text = self.km_entry.get().strip()
        km: float | None = None
        if km_text:
            try:
                km = float(km_text)
            except ValueError:
                messagebox.showerror("输入有误", "距离必须是数字")
                return None
            if km <= 0:
                messagebox.showerror("输入有误", "距离必须大于 0")
                return None

        day = self.date_entry.get().strip()
        try:
            date.fromisoformat(day)
        except ValueError:
            messagebox.showerror("输入有误", "日期格式应为 YYYY-MM-DD")
            return None

        return {
            "day": day,
            "type_": activity,
            "minutes": minutes,
            "km": km,
            "note": self.note_entry.get().strip(),
        }

    def on_add(self) -> None:
        values = self._read_form()
        if values is None:
            return
        try:
            records = tracker.load_records()
            tracker.add_record(records, **values)
            tracker.save_records(records)
        except ValueError as exc:
            messagebox.showerror("保存失败", str(exc))
            return

        for entry in (self.type_entry, self.minutes_entry, self.km_entry, self.note_entry):
            entry.delete(0, "end")
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, date.today().isoformat())
        self.refresh()

    def on_delete(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("提示", "请先在列表里选中一条记录")
            return

        row_values = self.tree.item(selected[0], "values")
        index = int(row_values[0])
        if not messagebox.askyesno("确认删除", f"确定删除第 {index} 条记录吗？"):
            return

        try:
            records = tracker.load_records()
            tracker.delete_record(records, index)
            tracker.save_records(records)
        except (ValueError, IndexError) as exc:
            messagebox.showerror("删除失败", str(exc))
            return
        self.refresh()

    def refresh(self) -> None:
        """重新读数据，刷新表格和底部统计。"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            records = tracker.load_records()
        except ValueError as exc:
            messagebox.showerror("读取失败", str(exc))
            return

        for index, record in enumerate(records, start=1):
            km = record.get("km")
            km_text = f"{km:g}" if km else "-"
            kcal = estimate_calories(
                record["type"], record["minutes"], DEFAULT_WEIGHT_KG
            )
            self.tree.insert(
                "",
                "end",
                values=(
                    index,
                    record.get("date", "?"),
                    record.get("type", "?"),
                    f"{record.get('minutes', 0):g}",
                    km_text,
                    kcal,
                    record.get("note", ""),
                ),
            )

        if not records:
            self.stats_label.config(text="还没有记录，从上方添加一条吧")
            return

        summary = tracker.summarize(records)
        total = summary["total"]
        kcal_total = sum(
            estimate_calories(r["type"], r["minutes"], DEFAULT_WEIGHT_KG)
            for r in records
        )
        self.stats_label.config(
            text=(
                f"共 {total['count']} 次 | {total['minutes']:g} 分钟 | "
                f"{total['km']:g} km | 约 {kcal_total} kcal"
            )
        )


def main() -> None:
    root = tk.Tk()
    StepApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
