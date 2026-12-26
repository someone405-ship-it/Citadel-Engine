import base64, io, os, stat, sys, tempfile, unittest, uuid, wave
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import voice_studio as VS

def _wav_bytes(seconds=0.25):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(22050)
        wf.writeframes(b"\x00\x00" * int(22050 * seconds))
    return buf.getvalue()

class VoiceStudioTests(unittest.TestCase):
    def setUp(self):
        self._old_path = os.environ.get("PATH", "")
        self.tmp = tempfile.TemporaryDirectory()
        bindir = Path(self.tmp.name) / "bin"; bindir.mkdir()
        stub = bindir / "espeak-ng"
        # fake espeak-ng: speak = write a real WAV to the -w target
        stub.write_text("#!/usr/bin/env python3\nimport sys, wave\nargs=sys.argv[1:]\nout=args[args.index('-w')+1]\n"
                        "with wave.open(out,'wb') as wf:\n    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(22050)\n"
                        "    wf.writeframes(b'\\x00\\x00'*11025)\n", encoding="utf-8")
        stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
        os.environ["PATH"] = str(bindir) + os.pathsep + self._old_path
        self.addCleanup(self._restore)
    def _restore(self):
        os.environ["PATH"] = self._old_path
        self.tmp.cleanup()

    def test_discover_and_design(self):
        d = VS.discover_engines()
        self.assertTrue(any(e["id"] == "system" and e["available"] for e in d["engines"]))
        self.assertEqual(VS.design_voice("fast squeaky goblin")["preset"]["id"], "goblin")
        self.assertEqual(VS.design_voice("deep warm narrator")["preset"]["id"], "narrator")

    def test_generate_logs_part_name(self):
        tag = "GoblinWarning" + uuid.uuid4().hex[:6]
        r = VS.generate({"text": "Warning: goblins ahead!", "name": tag, "actor": "antigravity", "engine": "system"})
        self.assertTrue(r["ok"]); self.assertEqual(r["part"], tag)
        self.assertTrue((VS._audio_dir() / r["file"]).is_file())
        self.assertIn(tag, r["log"]["message"])
        self.assertIn("antigravity", r["log"]["message"])
        parts = VS.list_parts()["parts"]
        self.assertTrue(any(p["name"] == tag for p in parts))
        VS.delete_part({"file": r["file"], "actor": "test"})

    def test_batch_and_upload_and_tag(self):
        btag = "BatchTest" + uuid.uuid4().hex[:6]
        r = VS.generate({"lines": ["Line one speaks.", "Line two speaks."], "name": btag, "actor": "opencode", "engine": "system"})
        self.assertEqual(r["count"], 2)
        up = VS.save_upload({"name": "MyRecording.wav", "data": base64.b64encode(_wav_bytes()).decode(), "actor": "user"}, "record")
        self.assertTrue(up["ok"])
        tagged = VS.tag_part({"file": up["file"], "tag": "NPC", "actor": "user"})
        self.assertEqual(tagged["tag"], "NPC")
        renamed = VS.rename_part({"file": up["file"], "new": "ShopVoice", "actor": "user"})
        self.assertEqual(renamed["part"], "ShopVoice")
        for p in VS.list_parts()["parts"]:
            if p["name"].startswith(btag) or p["name"] == "ShopVoice":
                VS.delete_part({"file": p["file"], "actor": "test"})

    def test_log_entries_named(self):
        tag = "LogCheck" + uuid.uuid4().hex[:6]
        VS.generate({"text": "Log check line.", "name": tag, "actor": "antigravity", "engine": "system"})
        logs = VS.recent_logs(10)["logs"]
        self.assertTrue(any(tag in (e.get("message") or "") for e in logs))
        for p in VS.list_parts()["parts"]:
            if p["name"] == tag:
                VS.delete_part({"file": p["file"], "actor": "test"})

if __name__ == "__main__": unittest.main()
