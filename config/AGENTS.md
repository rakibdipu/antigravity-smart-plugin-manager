# Antigravity On-Demand Skill & Plugin Management

To prevent excessive token consumption and keep context windows lean and fast, heavy plugins and skills are kept DISABLED by default.

### On-Demand Plugins:
- `firebase`: Firebase auth, Firestore, rules, App Hosting (13 skills)
- `data-agent-kit-plugin`: BigQuery, dbt, Dataform, GCP pipelines (37 skills)
- `science`: Biomedical research, genomics, molecular biology, chemistry (41 skills)
- `chrome-devtools-plugin`: Chrome DevTools debugging, network, performance (6 skills)
- `android-cli-plugin`: Android CLI tools, emulator, adb (3 skills)
- `ecc-claude-code`: Everything Claude Code SDLC workflows (292 skills)
- `moneyprinterturbo`: AI short video generator (1 skill)

### Agent Execution Protocol:
1. **Stay Lean**: Do NOT enable heavy plugins for generic questions or simple tasks.
2. **Automatic On-Demand Activation**:
   - If the user specifically asks for work requiring an inactive plugin (e.g. configuring Firebase, running BigQuery pipelines, or bio-science tasks), the agent should run:
     `plugin-manager enable <plugin_name>`
   - Proceed with the requested task using the activated skills/tools.
3. **Automatic Cleanup**:
   - Once the specialized workflow is finished, the agent should disable it back:
     `plugin-manager disable <plugin_name>` (or `plugin-manager reset`)
   - This ensures subsequent turns and future sessions do not leak unnecessary tokens.
