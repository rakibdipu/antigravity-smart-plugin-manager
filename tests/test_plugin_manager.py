import importlib.util
import json
import os
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT_PATH = (
    Path(__file__).resolve().parent.parent / "config" / "scripts" / "plugin_manager.py"
)


def load_module(config_dir: Path, mcp_dir: Path):
    os.environ["AGY_CONFIG_DIR"] = str(config_dir)
    os.environ["AGY_MCP_CACHE_DIR"] = str(mcp_dir)
    spec = importlib.util.spec_from_file_location("plugin_manager", SCRIPT_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestPluginManager(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.cfg_dir = self.root / "config"
        self.mcp_dir = self.root / "mcp"
        self.plugins_dir = self.cfg_dir / "plugins"
        self.plugins_dir.mkdir(parents=True)
        self.mcp_dir.mkdir(parents=True)

        # Create mock installed plugins
        for name, n_skills in [
            ("smart-plugin-manager", 1),
            ("flutter", 5),
            ("firebase", 2),
            ("gemini-api", 2),
            ("modern-web-guidance-plugin", 1),
            ("notebooklm", 1),
        ]:
            for i in range(n_skills):
                sdir = self.plugins_dir / name / "skills" / f"skill-{i}"
                sdir.mkdir(parents=True)
                (sdir / "SKILL.md").write_text(
                    f"---\nname: {name}-s{i}\ndescription: Sample skill {i} for {name}\n---\nBody\n",
                    encoding="utf-8",
                )

        # Add mock MCP cache for flutter
        f_mcp = self.mcp_dir / "flutter_dart-mcp"
        f_mcp.mkdir()
        (f_mcp / "hot_reload.json").write_text('{"name":"hot_reload"}', encoding="utf-8")

        self.pm = load_module(self.cfg_dir, self.mcp_dir)

    def tearDown(self):
        self.tmp.cleanup()

    def test_zero_trust_reset_disables_all_non_core(self):
        self.pm.cmd_reset()
        cfg = self.pm.load_config()
        self.assertTrue(cfg["plugins"]["smart-plugin-manager"]["enabled"])
        for p in ("flutter", "firebase", "gemini-api", "modern-web-guidance-plugin", "notebooklm"):
            self.assertFalse(cfg["plugins"][p]["enabled"])

    def test_pin_preserved_across_reset(self):
        self.pm.cmd_pin(["gemini-api"])
        self.pm.cmd_reset()
        cfg = self.pm.load_config()
        self.assertTrue(cfg["plugins"]["gemini-api"]["enabled"])
        self.assertFalse(cfg["plugins"]["flutter"]["enabled"])

        self.pm.cmd_reset(include_pinned=True)
        cfg = self.pm.load_config()
        self.assertFalse(cfg["plugins"]["gemini-api"]["enabled"])

    def test_enable_with_ttl_and_gc(self):
        self.pm.cmd_reset()
        self.pm.cmd_enable(["flutter"], ttl="1s")
        self.assertTrue(self.pm.load_config()["plugins"]["flutter"]["enabled"])

        # Force expiration in state
        state = self.pm.load_state()
        state["expires"]["flutter"] = time.time() - 5
        self.pm.save_state(state)

        expired_count = self.pm.cmd_gc(quiet=True)
        self.assertEqual(expired_count, 1)
        self.assertFalse(self.pm.load_config()["plugins"]["flutter"]["enabled"])

    def test_profile_flutter(self):
        self.pm.cmd_profile("flutter")
        cfg = self.pm.load_config()
        self.assertTrue(cfg["plugins"]["flutter"]["enabled"])
        self.assertTrue(cfg["plugins"]["firebase"]["enabled"])
        self.assertFalse(cfg["plugins"]["notebooklm"]["enabled"])

    def test_auto_detect_workspace(self):
        ws = self.root / "my-app"
        ws.mkdir()
        (ws / "pubspec.yaml").write_text("name: demo\n", encoding="utf-8")
        (ws / "firebase.json").write_text("{}\n", encoding="utf-8")

        detected = self.pm.detect_workspace_plugins(ws)
        self.assertEqual(detected, ["flutter", "firebase"])

        self.pm.cmd_auto(str(ws))
        cfg = self.pm.load_config()
        self.assertTrue(cfg["plugins"]["flutter"]["enabled"])
        self.assertTrue(cfg["plugins"]["firebase"]["enabled"])
        self.assertFalse(cfg["plugins"]["gemini-api"]["enabled"])

    def test_audit_and_sync_rules(self):
        self.pm.cmd_reset()
        m = self.pm.estimate_plugin_metrics("flutter")
        self.assertEqual(m["skills"], 5)
        self.assertEqual(m["mcp_tools"], 1)
        self.assertGreater(m["est_tokens"], 0)

        self.pm.cmd_sync_rules()
        agents_text = (self.cfg_dir / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("`flutter`", agents_text)
        self.assertNotIn("`smart-plugin-manager`", agents_text)


if __name__ == "__main__":
    unittest.main()
