#!/usr/bin/env python3
"""
Antigravity Smart Plugin Manager (v2.0)
Zero-Trust Default-OFF plugin manager with real token auditing, workflow profiles,
workspace auto-detection, TTL auto-expiration, and compact AGENTS.md syncing.
"""

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

CONFIG_DIR = Path(os.environ.get("AGY_CONFIG_DIR", Path.home() / ".gemini" / "config"))
CONFIG_PATH = CONFIG_DIR / "config.json"
PLUGINS_DIR = CONFIG_DIR / "plugins"
AGENTS_MD_PATH = CONFIG_DIR / "AGENTS.md"
STATE_PATH = CONFIG_DIR / "plugin-manager-state.json"
MCP_CACHE_DIR = Path(
    os.environ.get("AGY_MCP_CACHE_DIR", Path.home() / ".gemini" / "antigravity" / "mcp")
)

CORE_PLUGINS: Set[str] = {"smart-plugin-manager"}

PROFILES: Dict[str, List[str]] = {
    "lean": [],
    "web": ["modern-web-guidance-plugin", "chrome-devtools-plugin"],
    "flutter": ["flutter", "firebase"],
    "mobile": ["flutter", "android-cli-plugin", "firebase"],
    "ai": ["gemini-api", "ml-engineering", "google-antigravity-sdk"],
    "data": ["data-agent-kit-plugin", "ml-engineering"],
    "research": ["notebooklm", "google-developer-knowledge"],
    "maps": ["google_maps_platform", "modern-web-guidance-plugin"],
    "science": ["science"],
}

PLUGIN_HINTS: Dict[str, str] = {
    "flutter": "Flutter/Dart UI, widgets, tests, FFI, Dart MCP",
    "firebase": "Firebase Auth, Firestore, rules, hosting",
    "data-agent-kit-plugin": "BigQuery, dbt, Dataform, GCP pipelines",
    "science": "Biomedical, genomics, molecular biology, chemistry",
    "chrome-devtools-plugin": "Chrome DevTools debugging, network, perf",
    "android-cli-plugin": "Android CLI, ADB, emulator, Gradle",
    "ecc-claude-code": "Full SDLC workflows, TDD, architecture reviews",
    "moneyprinterturbo": "AI short video generator",
    "free-claude-code": "Claude Code CLI helper",
    "gemini-api": "Gemini API/Live/Omni SDK & docs MCP",
    "notebooklm": "NotebookLM notebooks, sources, studio MCP",
    "ml-engineering": "TimesFM, SCARF tabular, Airflow AI",
    "modern-web-guidance-plugin": "Modern HTML/CSS/JS, Chrome extensions",
    "google_maps_platform": "Google Maps Platform APIs & SDKs",
    "google-developer-knowledge": "Official Google developer docs search",
    "google-antigravity-sdk": "Google Antigravity (AGY) agent SDK",
}


def load_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return json.loads(json.dumps(default))
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else json.loads(json.dumps(default))
    except (json.JSONDecodeError, OSError):
        return json.loads(json.dumps(default))


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    tmp.replace(path)


def load_config() -> dict:
    return load_json(CONFIG_PATH, {"plugins": {}})


def save_config(cfg: dict) -> None:
    save_json(CONFIG_PATH, cfg)


def load_state() -> dict:
    state = load_json(STATE_PATH, {"pinned": [], "expires": {}})
    state.setdefault("pinned", [])
    state.setdefault("expires", {})
    return state


def save_state(state: dict) -> None:
    save_json(STATE_PATH, state)


def discover_installed_plugins() -> List[str]:
    if not PLUGINS_DIR.exists():
        return []
    return sorted(
        p.name for p in PLUGINS_DIR.iterdir() if p.is_dir() and not p.name.startswith(".")
    )


def get_plugin_enabled(cfg: dict, plugin_name: str) -> bool:
    plugins = cfg.get("plugins", {})
    if plugin_name in plugins and isinstance(plugins[plugin_name], dict):
        return bool(plugins[plugin_name].get("enabled", True))
    return True


def parse_frontmatter(text: str) -> str:
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    return match.group(1) if match else text[:250]


def estimate_plugin_metrics(plugin_name: str) -> dict:
    pdir = PLUGINS_DIR / plugin_name
    skills = 0
    skill_chars = 0
    rules_chars = 0
    agents = 0
    agent_chars = 0
    mcp_tools = 0
    mcp_chars = 0

    if pdir.exists():
        sdir = pdir / "skills"
        if sdir.exists():
            for root, _, files in os.walk(sdir, followlinks=True):
                if "SKILL.md" in files:
                    skills += 1
                    try:
                        txt = (Path(root) / "SKILL.md").read_text(encoding="utf-8", errors="ignore")
                        skill_chars += len(parse_frontmatter(txt)) + 75
                    except OSError:
                        skill_chars += 150

        rdir = pdir / "rules"
        if rdir.exists():
            for f in rdir.rglob("*.md"):
                try:
                    rules_chars += len(f.read_text(encoding="utf-8", errors="ignore"))
                except OSError:
                    pass

        adir = pdir / "agents"
        if adir.exists():
            for f in adir.rglob("*.md"):
                agents += 1
                try:
                    txt = f.read_text(encoding="utf-8", errors="ignore")
                    agent_chars += len(parse_frontmatter(txt)) + 60
                except OSError:
                    agent_chars += 100

        has_mcp_cfg = any(
            (pdir / fname).exists() for fname in ("mcp_config.json", ".mcp.json", "mcp.json")
        )
        if MCP_CACHE_DIR.exists():
            prefix = f"{plugin_name}_"
            for mdir in MCP_CACHE_DIR.iterdir():
                if mdir.is_dir() and mdir.name.startswith(prefix):
                    for jf in mdir.glob("*.json"):
                        mcp_tools += 1
                        # Lazy tools inject tool name (~24 chars); eager tools inject schema
                        try:
                            sz = jf.stat().st_size
                            mcp_chars += min(sz, 1600) if mcp_tools <= 2 else 48
                        except OSError:
                            mcp_chars += 48
        if has_mcp_cfg and mcp_tools == 0:
            mcp_tools = 1
            mcp_chars = 600

    est_tokens = max(0, (skill_chars + rules_chars + agent_chars + mcp_chars) // 4)
    return {
        "name": plugin_name,
        "skills": skills,
        "rules_bytes": rules_chars,
        "agents": agents,
        "mcp_tools": mcp_tools,
        "est_tokens": est_tokens,
    }


def parse_ttl(ttl_str: str) -> int:
    match = re.fullmatch(r"(\d+)\s*([smhd]?)", ttl_str.strip().lower())
    if not match:
        raise ValueError(f"Invalid TTL '{ttl_str}'. Use e.g. 30m, 2h, 90s, 1d.")
    val = int(match.group(1))
    unit = match.group(2) or "m"
    mult = {"s": 1, "m": 60, "h": 3600, "d": 86400}[unit]
    return val * mult


def format_remaining(expires_at: float) -> str:
    rem = int(expires_at - time.time())
    if rem <= 0:
        return "expired"
    if rem < 60:
        return f"{rem}s"
    if rem < 3600:
        return f"{rem // 60}m"
    return f"{rem // 3600}h{(rem % 3600) // 60}m"


def cmd_gc(quiet: bool = False) -> int:
    cfg = load_config()
    state = load_state()
    now = time.time()
    expired = [p for p, ts in list(state["expires"].items()) if ts <= now]
    if not expired:
        if not quiet:
            print("No expired plugins.")
        return 0

    cfg.setdefault("plugins", {})
    for p in expired:
        if p not in CORE_PLUGINS and p not in state["pinned"]:
            cfg["plugins"][p] = {"enabled": False}
        state["expires"].pop(p, None)
    save_config(cfg)
    save_state(state)
    if not quiet:
        print(f"Auto-disabled expired plugins: {', '.join(expired)}")
    return len(expired)


def cmd_audit(as_json: bool = False) -> None:
    cmd_gc(quiet=True)
    cfg = load_config()
    state = load_state()
    installed = discover_installed_plugins()
    pinned = set(state.get("pinned", []))
    expires = state.get("expires", {})

    rows = []
    for name in installed:
        m = estimate_plugin_metrics(name)
        m["enabled"] = get_plugin_enabled(cfg, name)
        m["core"] = name in CORE_PLUGINS
        m["pinned"] = name in pinned
        m["expires_at"] = expires.get(name)
        rows.append(m)

    rows.sort(key=lambda r: (-int(r["enabled"]), -r["est_tokens"], r["name"]))
    enabled_tokens = sum(r["est_tokens"] for r in rows if r["enabled"])
    disabled_tokens = sum(r["est_tokens"] for r in rows if not r["enabled"])
    core_tokens = sum(r["est_tokens"] for r in rows if r["core"])

    if as_json:
        print(
            json.dumps(
                {
                    "plugins": rows,
                    "enabled_tokens_per_turn": enabled_tokens,
                    "disabled_savings_per_turn": disabled_tokens,
                    "lean_target_tokens_per_turn": core_tokens,
                },
                indent=2,
            )
        )
        return

    print(
        f"{'Plugin':<32} | {'Status':<8} | {'Skills':>6} | {'MCP':>4} | {'~Tok/turn':>9} | {'Note'}"
    )
    print("-" * 82)
    for r in rows:
        status = "ENABLED" if r["enabled"] else "DISABLED"
        notes = []
        if r["core"]:
            notes.append("core")
        if r["pinned"]:
            notes.append("pinned")
        if r["expires_at"]:
            notes.append(f"ttl:{format_remaining(r['expires_at'])}")
        print(
            f"{r['name']:<32} | {status:<8} | {r['skills']:>6} | {r['mcp_tools']:>4} | {r['est_tokens']:>9,} | {', '.join(notes)}"
        )
    print("-" * 82)
    print(f"Active overhead:   ~{enabled_tokens:,} tokens/turn")
    print(f"Disabled savings:  ~{disabled_tokens:,} tokens/turn")
    if enabled_tokens > core_tokens:
        reclaimable = enabled_tokens - core_tokens
        print(
            f"Reclaimable now:   ~{reclaimable:,} tokens/turn  (run: plugin-manager reset)"
        )


def cmd_enable(names: List[str], ttl: Optional[str] = None) -> None:
    cfg = load_config()
    state = load_state()
    installed = set(discover_installed_plugins())
    cfg.setdefault("plugins", {})
    ttl_sec = parse_ttl(ttl) if ttl else None

    for name in names:
        if installed and name not in installed:
            print(f"[WARN] Plugin '{name}' not found in {PLUGINS_DIR}; enabling in config anyway.")
        cfg["plugins"][name] = {"enabled": True}
        if ttl_sec is not None:
            state["expires"][name] = time.time() + ttl_sec
            print(f"ENABLED  {name} (auto-disables in {ttl})")
        else:
            state["expires"].pop(name, None)
            print(f"ENABLED  {name}")

    save_config(cfg)
    save_state(state)


def cmd_disable(names: List[str]) -> None:
    cfg = load_config()
    state = load_state()
    cfg.setdefault("plugins", {})

    for name in names:
        if name in CORE_PLUGINS:
            print(f"[SKIP] '{name}' is a core plugin.")
            continue
        cfg["plugins"][name] = {"enabled": False}
        state["expires"].pop(name, None)
        print(f"DISABLED {name}")

    save_config(cfg)
    save_state(state)


def cmd_reset(include_pinned: bool = False) -> None:
    cfg = load_config()
    state = load_state()
    cfg.setdefault("plugins", {})
    pinned = set() if include_pinned else set(state.get("pinned", []))
    keep = CORE_PLUGINS | pinned

    installed = discover_installed_plugins()
    all_known = set(installed) | set(cfg["plugins"].keys())
    disabled_count = 0

    for name in sorted(all_known):
        if name in keep:
            cfg["plugins"][name] = {"enabled": True}
        else:
            cfg["plugins"][name] = {"enabled": False}
            state["expires"].pop(name, None)
            disabled_count += 1

    save_config(cfg)
    save_state(state)
    kept_str = ", ".join(sorted(keep))
    print(f"Reset complete: {disabled_count} plugin(s) disabled. Active: {kept_str}.")


def cmd_pin(names: List[str], unpin: bool = False) -> None:
    state = load_state()
    pinned = set(state.get("pinned", []))
    for name in names:
        if unpin:
            pinned.discard(name)
            print(f"UNPINNED {name}")
        else:
            pinned.add(name)
            print(f"PINNED   {name} (preserved across reset)")
    state["pinned"] = sorted(pinned)
    save_state(state)


def cmd_profile(profile_name: Optional[str]) -> None:
    if not profile_name or profile_name == "list":
        print("Available profiles:")
        for name, plist in PROFILES.items():
            desc = ", ".join(plist) if plist else "(core only — minimum tokens)"
            print(f"  {name:<10} -> {desc}")
        return

    if profile_name not in PROFILES:
        print(f"Unknown profile '{profile_name}'. Run 'plugin-manager profile list'.")
        sys.exit(1)

    cmd_reset(include_pinned=False)
    installed = set(discover_installed_plugins())
    targets = [p for p in PROFILES[profile_name] if not installed or p in installed]
    if targets:
        cmd_enable(targets)
    print(f"Profile '{profile_name}' applied.")


def detect_workspace_plugins(workspace: Path) -> List[str]:
    detected: List[str] = []

    def add(p: str) -> None:
        if p not in detected:
            detected.append(p)

    if (workspace / "pubspec.yaml").exists():
        add("flutter")
    if (workspace / "firebase.json").exists() or (workspace / ".firebaserc").exists():
        add("firebase")
    if (workspace / "dbt_project.yml").exists() or (workspace / "dataform.json").exists():
        add("data-agent-kit-plugin")
    if (
        (workspace / "build.gradle").exists()
        or (workspace / "build.gradle.kts").exists()
        or (workspace / "app" / "src" / "main" / "AndroidManifest.xml").exists()
    ):
        add("android-cli-plugin")
    if any(
        (workspace / f).exists()
        for f in ("package.json", "vite.config.ts", "vite.config.js", "next.config.js", "next.config.mjs")
    ):
        add("modern-web-guidance-plugin")

    # Inspect Python dependency files lightly
    py_deps = ""
    for dep_file in ("requirements.txt", "pyproject.toml"):
        fp = workspace / dep_file
        if fp.exists():
            try:
                py_deps += "\n" + fp.read_text(encoding="utf-8", errors="ignore").lower()
            except OSError:
                pass
    if "google-genai" in py_deps or "google-generativeai" in py_deps:
        add("gemini-api")
    if any(k in py_deps for k in ("timesfm", "pytorch-scarf", "apache-airflow-providers-common-ai")):
        add("ml-engineering")
    if "notebooklm" in py_deps:
        add("notebooklm")

    return detected


def cmd_auto(path_str: str, dry_run: bool = False) -> None:
    workspace = Path(path_str).expanduser().resolve()
    if not workspace.exists():
        print(f"Directory not found: {workspace}")
        sys.exit(1)

    installed = set(discover_installed_plugins())
    detected = detect_workspace_plugins(workspace)
    applicable = [p for p in detected if not installed or p in installed]

    print(f"Workspace: {workspace}")
    print(f"Detected:  {', '.join(applicable) if applicable else 'none (lean mode)'}")
    if dry_run:
        return

    cmd_reset(include_pinned=False)
    if applicable:
        cmd_enable(applicable)


def generate_compact_agents_md() -> str:
    installed = discover_installed_plugins()
    on_demand = [p for p in installed if p not in CORE_PLUGINS]
    lines = [
        "# Antigravity On-Demand Plugin Policy",
        "",
        "Non-core plugins stay DISABLED by default to minimize context tokens.",
        "",
        "## On-Demand Plugins",
    ]
    for name in on_demand:
        hint = PLUGIN_HINTS.get(name, "Specialized plugin")
        lines.append(f"- `{name}`: {hint}")
    lines += [
        "",
        "## Protocol",
        "1. Do NOT enable plugins for general tasks.",
        "2. Enable only when explicitly required: `plugin-manager enable <name> --ttl 30m`",
        "3. Disable immediately when done: `plugin-manager reset`",
        "",
    ]
    return "\n".join(lines)


def cmd_sync_rules() -> None:
    content = generate_compact_agents_md()
    AGENTS_MD_PATH.parent.mkdir(parents=True, exist_ok=True)
    AGENTS_MD_PATH.write_text(content, encoding="utf-8")
    est = len(content) // 4
    print(f"Synced compact {AGENTS_MD_PATH} (~{est} tokens).")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="plugin-manager",
        description="Zero-Trust On-Demand Plugin Manager for Google Antigravity",
    )
    sub = parser.add_subparsers(dest="command")

    p_list = sub.add_parser("list", help="List plugins with estimated token cost")
    p_list.add_argument("--json", action="store_true", help="Output JSON")

    p_audit = sub.add_parser("audit", help="Audit per-plugin token overhead and savings")
    p_audit.add_argument("--json", action="store_true", help="Output JSON")

    p_enable = sub.add_parser("enable", help="Enable one or more plugins")
    p_enable.add_argument("plugins", nargs="+", help="Plugin name(s)")
    p_enable.add_argument("--ttl", help="Auto-disable after duration (e.g. 30m, 2h)")

    p_disable = sub.add_parser("disable", help="Disable one or more plugins")
    p_disable.add_argument("plugins", nargs="+", help="Plugin name(s)")

    p_reset = sub.add_parser("reset", help="Disable all non-core (and non-pinned) plugins")
    p_reset.add_argument("--all", action="store_true", help="Also disable pinned plugins")

    p_pin = sub.add_parser("pin", help="Keep plugin(s) enabled across reset")
    p_pin.add_argument("plugins", nargs="+", help="Plugin name(s)")

    p_unpin = sub.add_parser("unpin", help="Remove plugin(s) from pinned list")
    p_unpin.add_argument("plugins", nargs="+", help="Plugin name(s)")

    p_prof = sub.add_parser("profile", help="Apply a workflow profile (or 'list')")
    p_prof.add_argument("name", nargs="?", default="list", help="Profile name or 'list'")

    p_auto = sub.add_parser("auto", help="Auto-detect and enable plugins for a workspace")
    p_auto.add_argument("path", nargs="?", default=".", help="Workspace directory")
    p_auto.add_argument("--dry-run", action="store_true", help="Show detected plugins only")

    sub.add_parser("gc", help="Disable any plugins whose --ttl has expired")
    sub.add_parser("sync-rules", help="Regenerate ultra-compact AGENTS.md from installed plugins")

    return parser


def main(argv: Optional[List[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command in ("list", "audit"):
        cmd_audit(as_json=args.json)
    elif args.command == "enable":
        try:
            cmd_enable(args.plugins, ttl=args.ttl)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.command == "disable":
        cmd_disable(args.plugins)
    elif args.command == "reset":
        cmd_reset(include_pinned=args.all)
    elif args.command == "pin":
        cmd_pin(args.plugins, unpin=False)
    elif args.command == "unpin":
        cmd_pin(args.plugins, unpin=True)
    elif args.command == "profile":
        cmd_profile(args.name)
    elif args.command == "auto":
        cmd_auto(args.path, dry_run=args.dry_run)
    elif args.command == "gc":
        cmd_gc(quiet=False)
    elif args.command == "sync-rules":
        cmd_sync_rules()


if __name__ == "__main__":
    main()
