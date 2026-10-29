#!/usr/bin/env python3
import json
import sys
import os
from pathlib import Path

CONFIG_PATH = Path.home() / ".gemini" / "config" / "config.json"
PLUGINS_DIR = Path.home() / ".gemini" / "config" / "plugins"

DEFAULT_DISABLED = [
    "ecc-claude-code",
    "science",
    "data-agent-kit-plugin",
    "firebase",
    "chrome-devtools-plugin",
    "android-cli-plugin",
    "moneyprinterturbo",
    "free-claude-code"
]

def load_config():
    if not CONFIG_PATH.exists():
        return {}
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_config(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

def get_plugin_status(cfg, plugin_name):
    plugins = cfg.get("plugins", {})
    if plugin_name in plugins:
        return plugins[plugin_name].get("enabled", True)
    return True

def list_plugins():
    cfg = load_config()
    print(f"{'Plugin Name':<30} | {'Status':<10} | {'Skills':<8}")
    print("-" * 55)
    for p in sorted(PLUGINS_DIR.iterdir()):
        if not p.is_dir():
            continue
        skills_dir = p / "skills"
        skill_count = 0
        if skills_dir.exists():
            for root, _, files in os.walk(skills_dir, followlinks=True):
                if "SKILL.md" in files:
                    skill_count += 1
        enabled = get_plugin_status(cfg, p.name)
        status = "ENABLED" if enabled else "DISABLED"
        print(f"{p.name:<30} | {status:<10} | {skill_count:<8}")

def set_plugin_state(plugin_name, enabled):
    cfg = load_config()
    if "plugins" not in cfg:
        cfg["plugins"] = {}
    cfg["plugins"][plugin_name] = {"enabled": enabled}
    save_config(cfg)
    state_str = "ENABLED" if enabled else "DISABLED"
    print(f"Plugin '{plugin_name}' is now {state_str}.")

def reset_to_defaults():
    cfg = load_config()
    if "plugins" not in cfg:
        cfg["plugins"] = {}
    for p in DEFAULT_DISABLED:
        cfg["plugins"][p] = {"enabled": false if False else False}
    save_config(cfg)
    print("Reset complete: Heavy plugins disabled for optimal token efficiency.")

def main():
    if len(sys.argv) < 2:
        print("Usage: plugin_manager.py [list|enable <plugin>|disable <plugin>|reset]")
        sys.exit(1)

    cmd = sys.argv[1].lower()
    if cmd == "list":
        list_plugins()
    elif cmd == "enable" and len(sys.argv) > 2:
        set_plugin_state(sys.argv[2], True)
    elif cmd == "disable" and len(sys.argv) > 2:
        set_plugin_state(sys.argv[2], False)
    elif cmd == "reset":
        reset_to_defaults()
    else:
        print(f"Unknown command or missing arguments: {sys.argv[1:]}")
        sys.exit(1)

if __name__ == "__main__":
    main()
