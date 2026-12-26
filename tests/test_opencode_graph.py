import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import citadel_graph, citadel_health, opencode_bridge as OB, studio_access

class FakeTransport:
    def __init__(self): self.calls = []
    def __call__(self, method, url, body, headers, timeout):
        self.calls.append((method, url, body))
        if url.endswith('/global/health'): return 200, {"healthy": True, "version": "1.2.3"}
        if url.endswith('/session') and method == 'GET': return 200, [{"id": "ses_1", "title": "T"}]
        if url.endswith('/session') and method == 'POST': return 200, {"id": "ses_9", "title": body.get("title", "")}
        if '/message' in url:
            assert body["parts"][0]["type"] == "text"
            return 200, {"id": "msg_1", "parts": [{"type": "text", "text": "done: spawner built"}]}
        return 404, {"error": {"message": "nope"}}

class OpenCodeTests(unittest.TestCase):
    def setUp(self):
        self.old = OB.transport; OB.transport = FakeTransport()
        self.addCleanup(lambda: setattr(OB, 'transport', self.old))
    def test_status_and_session_flow(self):
        st = OB.status(); self.assertTrue(st["server_healthy"]); self.assertEqual(st["session_count"], 1)
        s = OB.create_session("hello"); self.assertEqual(s["id"], "ses_9")
        r = OB.send_message("ses_9", "build it"); self.assertEqual(r["text"], "done: spawner built")
    def test_snippet_and_install_merge(self):
        snip = OB.mcp_snippet()
        self.assertIn("citadel", snip["mcp"])
        self.assertTrue(str(snip["mcp"]["citadel"]["command"][1]).endswith("citadel_mcp_server.py"))
        with tempfile.TemporaryDirectory() as td:
            cfg = Path(td) / "opencode.json"
            cfg.write_text(json.dumps({"theme": "dark", "mcp": {"mine": {"type": "local", "command": ["x"]}}}), encoding="utf-8")
            out = OB.install_mcp(config_path=cfg)
            merged = json.loads(cfg.read_text(encoding="utf-8"))
            self.assertEqual(merged["theme"], "dark"); self.assertIn("mine", merged["mcp"]); self.assertIn("citadel", merged["mcp"])
            self.assertEqual(len(out["written"]), 1)

class GraphTests(unittest.TestCase):
    def test_purpose_and_edges(self):
        with tempfile.TemporaryDirectory() as td:
            v = Path(td)
            (v / "Boss-AI.md").write_text("---\npurpose: Server boss brain; picks attacks every 2s.\ntags: combat, ai\n---\n# Boss AI\nUses [[Wave-Spawner]] and safe-remote.\n", encoding="utf-8")
            (v / "Wave-Spawner.md").write_text("# Wave Spawner\nSpawns waves. See [[Missing-Note]].\n", encoding="utf-8")
            g = citadel_graph.build_connections(v, modules=[{"id": "safe-remote", "name": "Safe Remote", "description": "Validated remote wrapper.", "category": "networking"}])
            by_id = {n["id"]: n for n in g["nodes"]}
            self.assertIn("Server boss brain", by_id["Boss-AI.md"]["purpose"])
            kinds = {(e["source"], e["target"], e["kind"]) for e in g["edges"]}
            self.assertIn(("Boss-AI.md", "Wave-Spawner.md", "links"), kinds)
            self.assertIn(("Boss-AI.md", "module:safe-remote", "uses_module"), kinds)
            self.assertTrue(any(k[2] == "missing_link" for k in kinds))
            self.assertEqual(by_id["module:safe-remote"]["purpose"], "Validated remote wrapper.")

class StudioWaitTests(unittest.TestCase):
    def test_wait_polls_until_ready(self):
        seq = iter([False, False, True])
        r = studio_access.wait_for_mcp(timeout_s=5, poll_s=0.01, probe=lambda: next(seq))
        self.assertTrue(r["ok"]); self.assertEqual(r["checks"], 3)
    def test_wait_times_out(self):
        r = studio_access.wait_for_mcp(timeout_s=0.05, poll_s=0.01, probe=lambda: False)
        self.assertFalse(r["ok"]); self.assertIn("hint", r)

class UpdateTests(unittest.TestCase):
    def test_version_compare(self):
        self.assertTrue(citadel_health.is_newer("2.3.0", "2.2.0"))
        self.assertFalse(citadel_health.is_newer("2.2.0", "2.2.0"))
        self.assertTrue(citadel_health.is_newer("v2.10.1", "2.9.9"))

if __name__ == "__main__": unittest.main()
