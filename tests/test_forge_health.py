import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import citadel_forge as F
import citadel_health as H
import engine_registry as E

class ForgeTests(unittest.TestCase):
    def test_palette_deterministic(self):
        a = F.generate("palette", 42); b = F.generate("palette", 42)
        self.assertEqual(a["swatches"], b["swatches"]); self.assertEqual(len(a["swatches"]), 5)
        self.assertTrue(all(s["hex"].startswith("#") and len(s["hex"]) == 7 for s in a["swatches"]))
    def test_quest_and_loot(self):
        q = F.generate("quest", 7, {"difficulty": 3}); self.assertEqual(q["difficulty"], 3); self.assertGreater(q["rewards"]["coins"], 0)
        loot = F.generate("loot", 5, {"rolls": 20})
        self.assertAlmostEqual(sum(w["chance_pct"] for w in loot["table"]), 100, places=1)
        self.assertEqual(len(loot["sample_rolls"]), 20)
    def test_curves_grow(self):
        w = F.generate("wave_curve", 1, {"levels": 6}); self.assertGreater(w["rows"][-1]["enemies"], w["rows"][0]["enemies"])
        e = F.generate("economy_curve", 1, {"levels": 6}); self.assertGreater(e["rows"][-1]["price"], e["rows"][0]["price"])
    def test_names_and_unknown(self):
        self.assertEqual(len(F.generate("zone_names", 9, {"count": 6})["names"]), 6)
        a = F.generate("archetype", 3, {"budget": 120}); self.assertEqual(a["total"], 120)
        with self.assertRaises(ValueError): F.generate("nope", 1)

class HealthTests(unittest.TestCase):
    def test_deep_health(self):
        h = H.deep_health(Path(__file__).resolve().parent.parent, "2.1.0", include_network=True)
        self.assertIn(h["status"], ("pass", "warn", "fail"))
        ids = {c["id"] for c in h["checks"]}
        self.assertTrue({"python", "required-files", "version-file", "ui-assets", "svc-ollama"} <= ids)

class RegistryTests(unittest.TestCase):
    def test_new_engines_present(self):
        ids = {e["id"] for e in E.discover_engines()}
        self.assertTrue({"forge", "defold", "construct", "bevy"} <= ids)
        for spec in E.ENGINE_SPECS:
            if spec["env"]: self.assertTrue(spec["env"].startswith("CITADEL_"), spec)

if __name__ == "__main__": unittest.main()
