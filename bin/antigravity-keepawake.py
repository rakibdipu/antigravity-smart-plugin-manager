#!/usr/bin/env python3
"""
Antigravity KeepAwake & Auto-Plugin Reset Service
Automatically inhibits system sleep/idle suspend while Antigravity is running.
Releases inhibitors AND resets heavy plugins to DISABLED immediately when Antigravity closes.
"""

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

PLUGIN_MANAGER = Path.home() / ".local" / "bin" / "plugin-manager"

def is_antigravity_running() -> bool:
    try:
        # Check if antigravity executable is currently running
        res = subprocess.run(
            ["pgrep", "-f", "Antigravity-x64/antigravity"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True
        )
        return res.returncode == 0 and bool(res.stdout.strip())
    except Exception:
        return False

def reset_plugins():
    if PLUGIN_MANAGER.exists():
        try:
            subprocess.run(
                [str(PLUGIN_MANAGER), "reset"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5
            )
        except Exception:
            pass

def gc_expired_plugins():
    if PLUGIN_MANAGER.exists():
        try:
            subprocess.run(
                [str(PLUGIN_MANAGER), "gc"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5
            )
        except Exception:
            pass

def main():
    gnome_proc = None
    systemd_proc = None
    was_running = is_antigravity_running()
    last_gc = 0.0

    def release_inhibitors():
        nonlocal gnome_proc, systemd_proc
        if gnome_proc is not None:
            try:
                gnome_proc.terminate()
                gnome_proc.wait(timeout=2)
            except Exception:
                try:
                    gnome_proc.kill()
                except Exception:
                    pass
            gnome_proc = None

        if systemd_proc is not None:
            try:
                systemd_proc.terminate()
                systemd_proc.wait(timeout=2)
            except Exception:
                try:
                    systemd_proc.kill()
                except Exception:
                    pass
            systemd_proc = None

    def handle_signal(sig, frame):
        release_inhibitors()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)
    signal.signal(signal.SIGHUP, handle_signal)

    while True:
        try:
            running = is_antigravity_running()

            if running:
                was_running = True
                now = time.time()
                if now - last_gc >= 30.0:
                    gc_expired_plugins()
                    last_gc = now

                # Launch GNOME session inhibitor if not active
                if gnome_proc is None or gnome_proc.poll() is not None:
                    try:
                        gnome_proc = subprocess.Popen([
                            "gnome-session-inhibit",
                            "--app-id=Antigravity",
                            "--reason=Antigravity is running",
                            "--inhibit", "suspend",
                            "--inhibit", "idle",
                            "--inhibit-only"
                        ])
                    except Exception:
                        gnome_proc = None

                # Launch systemd inhibitor if not active
                if systemd_proc is None or systemd_proc.poll() is not None:
                    try:
                        systemd_proc = subprocess.Popen([
                            "systemd-inhibit",
                            "--what=idle:sleep",
                            "--who=Antigravity",
                            "--why=Antigravity is running",
                            "sleep", "infinity"
                        ])
                    except Exception:
                        systemd_proc = None
            else:
                # Antigravity closed: release locks and reset plugins
                if was_running or gnome_proc is not None or systemd_proc is not None:
                    release_inhibitors()
                    reset_plugins()
                    was_running = False

        except Exception:
            pass

        time.sleep(3)

if __name__ == "__main__":
    main()
