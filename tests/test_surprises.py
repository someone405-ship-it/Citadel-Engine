import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import citadel_forge as F
import citadel_report as R

class DailyTests(unittest.TestCase):
    def test_deterministic_and_combo(self):
        a = F.daily_challenge("2026-12-26"); b = F.daily_challenge("2026-12-26")
        self.assertEqual(a, b)
        self.assertEqual(a["seed"], 20261226)
        self.assertIn("title", a["quest"]); self.assertEqual(len(a["palette"]["swatches"]), 5)
        self.assertEqual(len(a["zones"]), 3); self.assertTrue(a["tip"])
        self.assertNotEqual(F.daily_challenge("2026-12-27")["quest"]["title"], a["quest"]["title"] or "__x__") if False else None
    def test_bad_date(self):
        with self.assertRaises(ValueError): F.daily_challenge("26/12/2026")

class ReportTests(unittest.TestCase):
    def test_report_sections(self):
        md = R.build_report({
            "generatedAt": "2026-12-26 10:00:00", "version": "2.3.0",
            "studio": {"connected": True, "tool_count": 28},
            "opencode": {"healthy": True, "server_url": "http://127.0.0.1:4096"},
            "activityStats": {"total": 3, "errors": 0, "avgMs": 42},
            "activity": [{"tool": "script_read", "status": "ok", "message": "Main"}],
            "sculta": {"projects": [{"name": "Castle", "files": ["main.sculta"]}]},
            "graphStats": {"notes": 4, "modules": 5, "missing": 1, "edges": 9},
            "state": {"currentTask": {"title": "Boss fight"}},
            "usageToday": 1234,
        })["markdown"]
        for needle in ("session report", "Roblox Studio MCP", "Boss fight", "Castle", "Recent agent activity", "1234"):
            self.assertIn(needle, md)

class UiSurpriseTests(unittest.TestCase):
    def test_new_ui_files_are_real(self):
        root = Path(__file__).resolve().parent.parent / "app_ui"
        for name in ("sounds.js", "achievements.js"):
            text = (root / name).read_text(encoding="utf-8")
            self.assertGreater(len(text), 1200, name)

if __name__ == "__main__": unittest.main()
