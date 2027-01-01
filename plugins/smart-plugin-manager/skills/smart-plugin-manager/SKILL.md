---
name: smart-plugin-manager
description: >-
  Manage, audit, and activate Antigravity plugins on-demand (zero-trust default-OFF) to minimize context tokens.
---

# Smart Plugin Manager (v2.0 — Zero-Trust Default-OFF)

All non-core Antigravity plugins are **DISABLED by default**. Activate only what the current task explicitly requires, preferably with `--ttl`, and reset immediately after.

## Trigger Keywords → Plugin Mapping

| Plugin | Keywords / Task Signals |
| :--- | :--- |
| `flutter` | flutter, dart, pubspec.yaml, widget test, ffigen, go_router, dart mcp |
| `firebase` | firebase, firestore, firebase auth, cloud functions, app hosting |
| `gemini-api` | gemini api, google-genai, live api, omni flash, interactions api |
| `notebooklm` | notebooklm, notebooklm-py, gemini notebook, studio generate |
| `ml-engineering` | timesfm, scarf, tabular contrastive, airflow ai, @task.llm |
| `modern-web-guidance-plugin` | chrome extension, manifest v3, modern css, view transitions, popover |
| `data-agent-kit-plugin` | bigquery, dbt, dataform, gcp data pipeline, analytics engineering |
| `science` | genomics, biomedical, pubchem, chembl, pdb, molecule, bioinformatics |
| `chrome-devtools-plugin` | chrome devtools, lighthouse, dom inspector, network profiling |
| `android-cli-plugin` | adb, android emulator, apk, avd, gradle build |
| `google_maps_platform` | google maps api, geocoding, routes api, places api |
| `google-developer-knowledge` | gcloud cli docs, official google cloud / developer docs |
| `google-antigravity-sdk` | antigravity sdk, agy agent sdk |
| `ecc-claude-code` | full SDLC, architecture review, TDD workflow, E2E test plan |
| `moneyprinterturbo` | short video, tiktok, reels, youtube shorts, moneyprinter |

## CLI Commands

```bash
plugin-manager audit                        # Token cost per plugin + savings
plugin-manager enable <name> --ttl 30m      # Enable temporarily (auto-disables)
plugin-manager disable <name>               # Disable specific plugin(s)
plugin-manager reset                        # Disable all non-core plugins
plugin-manager profile <lean|web|flutter|ai|data|mobile|research>
plugin-manager auto [dir]                   # Auto-detect plugins from project files
plugin-manager pin <name> / unpin <name>    # Preserve across reset
plugin-manager sync-rules                   # Regenerate compact AGENTS.md
```

## Lifecycle

1. **Detect** explicit user need matching a plugin above.
2. **Enable** with TTL: `plugin-manager enable <plugin> --ttl 30m`
3. **Execute** the specialized task.
4. **Cleanup** immediately: `plugin-manager disable <plugin>` (or `plugin-manager reset`).
