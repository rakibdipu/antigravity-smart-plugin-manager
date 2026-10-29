---
name: smart-plugin-manager
description: >-
  Manage and activate Antigravity plugins strictly on-demand to save context tokens.
  Use when the user requests tasks requiring inactive capabilities (such as Firebase,
  BigQuery/Data pipelines, Biomedical/Science research, Chrome DevTools, Android CLI, or ECC workflows).
---

# Smart Plugin Manager (On-Demand Activation)

Antigravity operates in a lean, token-efficient state where heavy plugin suites are **DISABLED by default**.
This skill governs the full lifecycle: detect → enable → work → disable.

---

## Trigger Keywords → Plugin Mapping

When the user's request contains any of the keywords below, run `plugin-manager enable <plugin>` BEFORE starting the task.

| Plugin | Keywords / Task Signals |
| :--- | :--- |
| `firebase` | firebase, firestore, auth, authentication, cloud functions, hosting, firebase rules, firebase storage, firebase AI |
| `data-agent-kit-plugin` | bigquery, dbt, dataform, data pipeline, GCP data, SQL pipeline, ELT, ETL, dataset, analytics engineering |
| `science` | protein, genomics, biomedical, pubchem, chembl, pdb, molecule, dna, sequence, bioinformatics, drug discovery |
| `chrome-devtools-plugin` | chrome devtools, network tab, performance profiling, lighthouse, dom inspector, browser debug, devtools |
| `android-cli-plugin` | adb, android emulator, apk, gradle build, android debug, avd, android cli |
| `ecc-claude-code` | full SDLC, architecture review, TDD workflow, E2E test plan, code review workflow, technical debt analysis, system design |
| `moneyprinterturbo` | short video, ai video, tiktok video, reels, youtube shorts, moneyprinter, video generation |

---

## Lifecycle Rules

```
1. DETECT  → User message matches a keyword above
2. ENABLE  → Run:  plugin-manager enable <plugin_name>
3. WORK    → Execute the full task using the now-active skills/tools
4. DISABLE → Run:  plugin-manager disable <plugin_name>
             (or)  plugin-manager reset   (for full reset)
```

### Strict Rules:
- **Never** enable a plugin for tasks that don't require it.
- **Always** disable the plugin immediately after task completion.
- **One plugin at a time** unless the task explicitly requires multiple.
- If unsure whether a plugin is needed, **do NOT enable it**.

---

## CLI Commands

```bash
plugin-manager list                     # see all plugins + status
plugin-manager enable <plugin_name>     # enable one plugin
plugin-manager disable <plugin_name>    # disable one plugin
plugin-manager reset                    # disable ALL heavy plugins
```

---

## Example Flows

**User: "Firebase auth সেটআপ করে দাও"**
```bash
plugin-manager enable firebase
# → task executes with 13 Firebase skills active
plugin-manager disable firebase
```

**User: "BigQuery এ SQL pipeline বানাও"**
```bash
plugin-manager enable data-agent-kit-plugin
# → task executes with 37 Data skills active
plugin-manager disable data-agent-kit-plugin
```

**User: "Android ADB দিয়ে apk install করো"**
```bash
plugin-manager enable android-cli-plugin
# → task executes with 3 Android skills active
plugin-manager disable android-cli-plugin
```
