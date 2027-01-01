#!/usr/bin/env bash
# ============================================================
#  Antigravity Smart Plugin Manager - Auto Installer
#  GitHub: https://github.com/rakibdipu/antigravity-smart-plugin-manager
#
#  Usage:
#    git clone https://github.com/rakibdipu/antigravity-smart-plugin-manager.git
#    cd antigravity-smart-plugin-manager
#    bash install.sh
# ============================================================

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GEMINI_CONFIG="$HOME/.gemini/config"
LOCAL_BIN="$HOME/.local/bin"
PLUGINS_DIR="$GEMINI_CONFIG/plugins/smart-plugin-manager"
AGY_APPS="$HOME/.local/share/applications"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

info()    { echo -e "${BLUE}[INFO]${NC}  $*"; }
success() { echo -e "${GREEN}[OK]${NC}    $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC}  $*"; }
error()   { echo -e "${RED}[ERROR]${NC} $*"; exit 1; }

echo ""
echo -e "${BLUE}======================================================${NC}"
echo -e "${BLUE}  Antigravity Smart Plugin Manager - Installer${NC}"
echo -e "${BLUE}======================================================${NC}"
echo ""

# ── Detect Antigravity installation ──────────────────────────
info "Detecting Antigravity installation..."
AGY_EXEC=""
for candidate in \
    "$HOME/Downloads/Antigravity/Antigravity-x64/antigravity" \
    "/opt/Antigravity/antigravity" \
    "/usr/local/bin/antigravity"; do
    if [ -x "$candidate" ]; then
        AGY_EXEC="$candidate"
        break
    fi
done

if [ -z "$AGY_EXEC" ]; then
    warn "Could not auto-detect Antigravity binary."
    read -rp "  Enter full path to Antigravity binary: " AGY_EXEC
    [ -x "$AGY_EXEC" ] || error "Executable not found: $AGY_EXEC"
fi
success "Found Antigravity at: $AGY_EXEC"

AGY_DIR="$(dirname "$AGY_EXEC")"

# ── Create required directories ───────────────────────────────
info "Creating directories..."
mkdir -p "$GEMINI_CONFIG/scripts"
mkdir -p "$PLUGINS_DIR/skills/smart-plugin-manager"
mkdir -p "$PLUGINS_DIR/rules"
mkdir -p "$LOCAL_BIN"
mkdir -p "$AGY_APPS"
success "Directories ready."

# ── 1. Install plugin_manager.py ─────────────────────────────
info "Installing plugin_manager.py..."
cp "$REPO_DIR/config/scripts/plugin_manager.py" "$GEMINI_CONFIG/scripts/plugin_manager.py"
chmod +x "$GEMINI_CONFIG/scripts/plugin_manager.py"
ln -sf "$GEMINI_CONFIG/scripts/plugin_manager.py" "$LOCAL_BIN/plugin-manager"
success "plugin-manager installed → $LOCAL_BIN/plugin-manager"

# ── 2. Install Smart Plugin Manager plugin ───────────────────
info "Installing smart-plugin-manager Antigravity plugin..."
cp "$REPO_DIR/plugins/smart-plugin-manager/plugin.json"                                "$PLUGINS_DIR/plugin.json"
cp "$REPO_DIR/plugins/smart-plugin-manager/skills/smart-plugin-manager/SKILL.md"      "$PLUGINS_DIR/skills/smart-plugin-manager/SKILL.md"
cp "$REPO_DIR/plugins/smart-plugin-manager/rules/AGENTS.md"                           "$PLUGINS_DIR/rules/AGENTS.md"
success "smart-plugin-manager plugin installed."

# ── 3. Configure default plugin states (Zero-Trust Default-OFF) ──
info "Configuring Zero-Trust Default-OFF plugin states..."
EXISTING_CONFIG="$GEMINI_CONFIG/config.json"

if [ ! -f "$EXISTING_CONFIG" ]; then
    cp "$REPO_DIR/config/config.json" "$EXISTING_CONFIG"
    info "config.json installed fresh."
fi
"$LOCAL_BIN/plugin-manager" reset
success "All non-core plugins disabled by default."

# ── 4. Install & sync ultra-compact global AGENTS.md rules ────
info "Syncing ultra-compact global AGENTS.md rules..."
GLOBAL_AGENTS="$GEMINI_CONFIG/AGENTS.md"
if [ -f "$GLOBAL_AGENTS" ]; then
    warn "AGENTS.md already exists. Backing up to AGENTS.md.bak"
    cp "$GLOBAL_AGENTS" "${GLOBAL_AGENTS}.bak"
fi
"$LOCAL_BIN/plugin-manager" sync-rules
success "Global AGENTS.md synced."

# ── 5. Install keepawake + auto-reset service ─────────────────
info "Installing antigravity-keepawake.py..."
# Patch the Antigravity binary path in keepawake script
sed "s|Antigravity-x64/antigravity|${AGY_EXEC}|g" \
    "$REPO_DIR/bin/antigravity-keepawake.py" > "$LOCAL_BIN/antigravity-keepawake.py"
chmod +x "$LOCAL_BIN/antigravity-keepawake.py"
success "antigravity-keepawake.py installed."

# Install as systemd user service if systemd available
if command -v systemctl &>/dev/null; then
    SYSTEMD_USER_DIR="$HOME/.config/systemd/user"
    mkdir -p "$SYSTEMD_USER_DIR"
    SVCFILE="$SYSTEMD_USER_DIR/antigravity-keepawake.service"

    if [ ! -f "$SVCFILE" ]; then
        cat > "$SVCFILE" <<SERVICE
[Unit]
Description=Antigravity Sleep Inhibitor & Auto Plugin Reset Service
After=graphical-session.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 $LOCAL_BIN/antigravity-keepawake.py
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
SERVICE
        systemctl --user daemon-reload
        systemctl --user enable antigravity-keepawake.service
        systemctl --user start  antigravity-keepawake.service
        success "Systemd service installed and started."
    else
        systemctl --user restart antigravity-keepawake.service
        success "Existing systemd service restarted."
    fi
else
    warn "systemd not found. You can run keepawake manually: python3 $LOCAL_BIN/antigravity-keepawake.py"
fi

# ── 6. Install antigravity-run wrapper ───────────────────────
info "Installing antigravity-run wrapper..."
sed "s|\${HOME}/Downloads/Antigravity/Antigravity-x64/antigravity|${AGY_EXEC}|g" \
    "$REPO_DIR/bin/antigravity-run" > "$LOCAL_BIN/antigravity-run"
chmod +x "$LOCAL_BIN/antigravity-run"
success "antigravity-run installed → $LOCAL_BIN/antigravity-run"

# ── 7. Patch desktop launcher ─────────────────────────────────
info "Patching desktop launcher..."
DESKTOP_FILE="$AGY_APPS/antigravity.desktop"
if [ -f "$DESKTOP_FILE" ]; then
    cp "$DESKTOP_FILE" "${DESKTOP_FILE}.bak"
    # Replace the Exec line to use our wrapper
    sed -i "s|^Exec=.*|Exec=$LOCAL_BIN/antigravity-run|" "$DESKTOP_FILE"
    success "Desktop launcher updated."
else
    warn "No antigravity.desktop found. Creating one..."
    ICON_PATH="$HOME/.local/share/icons/antigravity.png"
    cat > "$DESKTOP_FILE" <<DESKTOP
[Desktop Entry]
Name=Antigravity
Comment=Antigravity AI Coding Assistant
Exec=$LOCAL_BIN/antigravity-run
Icon=$ICON_PATH
Terminal=false
Type=Application
Categories=Development;IDE;
StartupWMClass=Antigravity
DESKTOP
    success "Desktop launcher created."
fi

# ── Final verification ────────────────────────────────────────
echo ""
echo -e "${GREEN}======================================================${NC}"
echo -e "${GREEN}  Installation Complete! ✓${NC}"
echo -e "${GREEN}======================================================${NC}"
echo ""
echo "  Quick test:"
echo "    plugin-manager audit"
echo ""
echo "  Token & Plugin Audit:"
"$LOCAL_BIN/plugin-manager" audit
echo ""
echo -e "${YELLOW}  Note:${NC} Restart Antigravity for changes to take effect."
echo ""
