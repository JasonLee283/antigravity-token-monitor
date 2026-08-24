"""
Installation & Sidecar Registration Script for Antigravity Token Monitor
"""

import os
import sys
import json
import shutil

SIDECAR_ID = "token-monitor"


def get_paths():
    user_home = os.path.expanduser("~")
    config_dir = os.path.join(user_home, ".gemini", "config")
    sidecars_dir = os.path.join(config_dir, "sidecars", SIDECAR_ID)
    config_json_path = os.path.join(config_dir, "config.json")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return config_dir, sidecars_dir, config_json_path, script_dir


def install():
    config_dir, sidecars_dir, config_json_path, script_dir = get_paths()
    print("Installing Antigravity Token Monitor Sidecar...")

    # 1. Create target sidecar folder: ~/.gemini/config/sidecars/token-monitor/
    os.makedirs(sidecars_dir, exist_ok=True)

    # 2. Prepare sidecar.json pointing to the current script directory
    sidecar_config = {
        "description": "Antigravity Real-Time Context & Token Usage Monitor",
        "display_name": "Token Monitor",
        "command": sys.executable,  # Use current python executable
        "args": [os.path.join(script_dir, "main.py")],
        "restart_policy": "always",
    }

    sidecar_json_file = os.path.join(sidecars_dir, "sidecar.json")
    with open(sidecar_json_file, "w", encoding="utf-8") as f:
        json.dump(sidecar_config, f, indent=2, ensure_ascii=False)
    print(f"  [+] Created Sidecar manifest at: {sidecar_json_file}")

    # 3. Update ~/.gemini/config/config.json to enable the sidecar
    config_data = {}
    if os.path.exists(config_json_path):
        try:
            with open(config_json_path, "r", encoding="utf-8") as f:
                config_data = json.load(f)
        except Exception:
            config_data = {}

    if "sidecars" not in config_data:
        config_data["sidecars"] = {}

    config_data["sidecars"][SIDECAR_ID] = {
        "enabled": True
    }

    with open(config_json_path, "w", encoding="utf-8") as f:
        json.dump(config_data, f, indent=2, ensure_ascii=False)
    print(f"  [+] Enabled Sidecar in: {config_json_path}")

    print("\n[SUCCESS] Installation complete! Antigravity will now automatically launch and supervise the Token Monitor.")
    print("Tip: You can also start the floating widget standalone at any time by double-clicking 'run_gui.pyw' or 'run.bat'.")


def uninstall():
    config_dir, sidecars_dir, config_json_path, script_dir = get_paths()
    print("Uninstalling Antigravity Token Monitor Sidecar...")

    # 1. Remove sidecar directory
    if os.path.exists(sidecars_dir):
        shutil.rmtree(sidecars_dir)
        print(f"  [-] Removed: {sidecars_dir}")

    # 2. Disable in config.json
    if os.path.exists(config_json_path):
        try:
            with open(config_json_path, "r", encoding="utf-8") as f:
                config_data = json.load(f)
            if "sidecars" in config_data and SIDECAR_ID in config_data["sidecars"]:
                del config_data["sidecars"][SIDECAR_ID]
                with open(config_json_path, "w", encoding="utf-8") as f:
                    json.dump(config_data, f, indent=2, ensure_ascii=False)
                print(f"  [-] Disabled in config.json")
        except Exception as e:
            print(f"  [!] Note: {e}")

    print("\n[SUCCESS] Uninstalled successfully.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ["uninstall", "--uninstall", "-u"]:
        uninstall()
    else:
        install()
