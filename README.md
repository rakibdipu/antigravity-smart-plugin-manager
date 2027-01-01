# Antigravity Smart Plugin Manager (v2.0)

[![CI](https://github.com/rakibdipu/antigravity-smart-plugin-manager/actions/workflows/ci.yml/badge.svg)](https://github.com/rakibdipu/antigravity-smart-plugin-manager/actions/workflows/ci.yml)

**Zero-Trust Default-OFF plugin manager for Google Antigravity (AGY)** — dynamically disables all non-core plugins (skills, rules, agents, and MCP servers), audits per-plugin token overhead, auto-detects project plugins, and auto-expires temporary activations via `--ttl`.

## Why v2.0?

In v1.0, a hardcoded 8-plugin blacklist left newly installed or secondary plugins (`flutter`, `notebooklm`, `gemini-api`, `ml-engineering`, `modern-web-guidance-plugin`, etc.) enabled on every turn — silently leaking **~7,440 tokens/turn** (23+ Flutter skills, 38 NotebookLM MCP tools, eager Gemini API schemas, etc.).

**v2.0 switches to Zero-Trust Default-OFF:**
- Every installed non-core plugin is discovered dynamically and disabled by default.
- Only `smart-plugin-manager` stays active (**~95–165 tokens/turn**).
- Activate plugins on demand with `--ttl 30m`, workflow profiles, or automatic workspace detection.

| Mode | Active Plugins | Estimated Context Overhead | Savings vs. All Enabled |
| :--- | :--- | :--- | :--- |
| All plugins enabled | 17 | ~140,155 tokens/turn | — |
| v1.0 (8-plugin blacklist) | 9 | ~7,440 tokens/turn | 94.7% |
| **v2.0 (Zero-Trust Default-OFF)** | **1 (`core`)** | **~110 tokens/turn** | **99.9%** |

## Key Features

- **Zero-Trust Default-OFF (`reset`)**: Dynamically scans `~/.gemini/config/plugins/` and disables all non-core, non-pinned plugins (future-proof when you install new plugins).
- **Real Token Audit (`audit` / `list`)**: Estimates per-turn token cost for every plugin across `SKILL.md` frontmatter, `rules/*.md`, `agents/*.md`, and cached MCP tool schemas (`~/.gemini/antigravity/mcp/`). Supports `--json`.
- **TTL Auto-Expiration (`enable <plugin> --ttl 30m`)**: Automatically disables forgotten plugins via `plugin-manager gc` (run every 30s by `antigravity-keepawake.py`).
- **Workflow Profiles (`profile <name>`)**: One-command presets (`lean`, `web`, `flutter`, `mobile`, `ai`, `data`, `research`, `maps`, `science`).
- **Workspace Auto-Detection (`auto [dir]`)**: Scans `pubspec.yaml`, `firebase.json`, `package.json`, `dbt_project.yml`, `build.gradle`, `requirements.txt`, and `pyproject.toml` to enable only what the current repo needs.
- **Pin / Unpin (`pin <plugin>`)**: Keep favorite plugins enabled across `reset`.
- **Ultra-Compact `AGENTS.md` Sync (`sync-rules`)**: Auto-generates a lean `~/.gemini/config/AGENTS.md` from your installed plugins without duplicating rules.
- **Auto-Cleanup on Exit**: `antigravity-run` and `antigravity-keepawake.py` reset plugins automatically when Antigravity closes.

## Installation

```bash
git clone https://github.com/rakibdipu/antigravity-smart-plugin-manager.git
cd antigravity-smart-plugin-manager
bash install.sh
```

Restart Antigravity after installation for the updated plugin states to take effect.

## Usage

```bash
# Audit per-plugin token cost and reclaimable overhead
plugin-manager audit
plugin-manager audit --json

# Enable plugin(s) temporarily (auto-disables after 30 minutes)
plugin-manager enable flutter firebase --ttl 30m

# Disable specific plugin(s) or reset everything to lean mode
plugin-manager disable flutter
plugin-manager reset
plugin-manager reset --all          # also disables pinned plugins

# Switch workflow profiles
plugin-manager profile list
plugin-manager profile web
plugin-manager profile ai
plugin-manager profile lean

# Auto-detect required plugins from current project directory
plugin-manager auto .
plugin-manager auto /path/to/project --dry-run

# Pin / unpin plugins you want preserved across reset
plugin-manager pin modern-web-guidance-plugin
plugin-manager unpin modern-web-guidance-plugin

# Regenerate ultra-compact ~/.gemini/config/AGENTS.md
plugin-manager sync-rules

# Manually expire any TTL-lapsed plugins
plugin-manager gc
```

## Development & Testing

Zero external Python dependencies (Python 3.8+ standard library only):

```bash
python3 -m unittest discover -s tests -v
bash -n install.sh bin/antigravity-run
```

## License

MIT License — see [LICENSE](LICENSE) for details.
