import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import tracker


class TrackerTests(unittest.TestCase):
    def test_load_missing_file_returns_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(tracker.load_records(Path(tmp) / "nope.json"), [])

    def test_save_and_load_roundtrip(self):
        records = [
            {"date": "2026-12-17", "type": "跑步", "minutes": 30, "km": 5.0, "note": ""}
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sub" / "records.json"
            tracker.save_records(records, path)
            self.assertEqual(tracker.load_records(path), records)

    def test_add_and_delete(self):
        records = []
        tracker.add_record(records, day="2026-12-17", type_=" 跑步 ",
                           minutes=30, km=5, note=" 操场 ")
        self.assertEqual(records[0]["type"], "跑步")
        self.assertEqual(records[0]["note"], "操场")
        removed = tracker.delete_record(records, 1)
        self.assertEqual(removed["type"], "跑步")
        self.assertEqual(records, [])
        with self.assertRaises(IndexError):
            tracker.delete_record(records, 1)

    def test_filter_recent(self):
        records = [
            {"date": "2026-12-17", "type": "跑步", "minutes": 30},
            {"date": "2026-12-10", "type": "跑步", "minutes": 20},
            {"date": "bad", "type": "跑步", "minutes": 10},
        ]
        result = tracker.filter_recent(records, 7, today=date(2026, 12, 17))
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["date"], "2026-12-17")
        self.assertEqual(len(tracker.filter_recent(records, None)), 3)

    def test_summarize(self):
        records = [
            {"date": "2026-12-17", "type": "跑步", "minutes": 30, "km": 5},
            {"date": "2026-12-16", "type": "跑步", "minutes": 20, "km": 3},
            {"date": "2026-12-15", "type": "力量", "minutes": 40},
        ]
        summary = tracker.summarize(records)
        self.assertEqual(summary["total"], {"count": 3, "minutes": 90.0, "km": 8.0})
        self.assertEqual(summary["by_type"]["跑步"]["count"], 2)
        self.assertEqual(summary["by_type"]["力量"]["km"], 0.0)


if __name__ == "__main__":
    unittest.main()
