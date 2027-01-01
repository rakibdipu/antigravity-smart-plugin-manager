# Antigravity On-Demand Plugin Policy

Non-core plugins stay DISABLED by default to minimize context tokens.

## On-Demand Plugins
- `flutter`: Flutter/Dart UI, widgets, tests, FFI, Dart MCP
- `firebase`: Firebase Auth, Firestore, rules, hosting
- `gemini-api`: Gemini API/Live/Omni SDK & docs MCP
- `notebooklm`: NotebookLM notebooks, sources, studio MCP
- `ml-engineering`: TimesFM, SCARF tabular, Airflow AI
- `modern-web-guidance-plugin`: Modern HTML/CSS/JS, Chrome extensions
- `data-agent-kit-plugin`: BigQuery, dbt, Dataform, GCP pipelines
- `science`: Biomedical, genomics, molecular biology, chemistry
- `chrome-devtools-plugin`: Chrome DevTools debugging, network, perf
- `android-cli-plugin`: Android CLI, ADB, emulator, Gradle
- `google_maps_platform`: Google Maps Platform APIs & SDKs
- `google-developer-knowledge`: Official Google developer docs search
- `google-antigravity-sdk`: Google Antigravity (AGY) agent SDK
- `ecc-claude-code`: Full SDLC workflows, TDD, architecture reviews
- `moneyprinterturbo`: AI short video generator

## Protocol
1. Do NOT enable plugins for general tasks.
2. Enable only when explicitly required: `plugin-manager enable <name> --ttl 30m`
3. Disable immediately when done: `plugin-manager reset`
