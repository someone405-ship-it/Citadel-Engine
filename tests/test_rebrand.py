import sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
# Repo-owned sources must carry no legacy branding. Vendored third_party/,
# the bundled luma_castle project and binary extras keep their own licences
# and are audited separately (see REBRAND-NOTES.md). Legacy ZS_* env names
# survive only as documented upgrade aliases in backend files.
ALLOW_SUBSTRINGS = ("ZS_APP_PORT", "ZS_BRIDGE_PORT", "ZS_STUDIO_MCP")
SKIP_DIRS = {"third_party", "integrations", "extras", ".git", "__pycache__"}
SKIP_SUFFIX = {".png", ".jpg", ".rbxl", ".exe", ".mp4", ".pyc", ".b64"}

def _owned_text_files():
    for p in ROOT.rglob("*"):
        if not p.is_file(): continue
        if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts): continue
        if p.suffix.lower() in SKIP_SUFFIX: continue
        if p.name in ("test_rebrand.py", "REBRAND-NOTES.md"): continue
        try: yield p, p.read_text(encoding="utf-8", errors="strict")
        except Exception: continue

class RebrandTests(unittest.TestCase):
    def test_no_legacy_brand_strings(self):
        bad = []
        banned = ("zeroscript", "zero script", "zs-splash", "zs-winbar", "ZSWorkspace", "ZS_LOGOS")
        for p, text in _owned_text_files():
            if p.name == "CHANGELOG.md":
                # Idea attribution ("adapted from the X v2.3.0 release notes")
                # is a credit, not Citadel branding — allow that one phrase.
                text = text.replace("ZeroScript-Free", "upstream")
            for b in banned:
                if b.lower() in text.lower() and b not in ALLOW_SUBSTRINGS:
                    bad.append(f"{p.relative_to(ROOT)}: {b}")
        self.assertEqual(bad, [])
    def test_stubs_replaced_with_real_panels(self):
        for rel in ("dashboard.js", "game-templates.js", "knowledge-vault.js", "memory-vault.js",
                    "skill-health.js", "unified-modules.js", "connection-doctor.js", "forge.js"):
            text = (ROOT / "app_ui" / rel).read_text(encoding="utf-8")
            self.assertGreater(len(text), 1500, rel)
            self.assertNotIn("{ ready: true };\n", text.strip()[-120:], rel)

if __name__ == "__main__": unittest.main()
