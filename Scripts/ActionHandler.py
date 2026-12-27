import sys
import os
import subprocess
import json
import webbrowser

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_FILE = os.path.join(BASE_DIR, "deck_config.json")
STATE_FILE = os.path.join(BASE_DIR, "current_state.json")
DECK_MANAGER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DeckManager.py")


def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def normalize_web_url(url: str) -> str:
    url = url.strip()
    if not url:
        return ""
    lower = url.lower()
    if not (lower.startswith("http://") or lower.startswith("https://")):
        url = "https://" + url
    return url


def execute_action(action_type: str, target: str):
    if action_type in ("app", "shortcut"):
        if not target:
            return
        try:
            os.startfile(target)
        except Exception:
            subprocess.Popen(["cmd", "/c", "start", '""', target])

    elif action_type == "web":
        url = normalize_web_url(target)
        if url:
            webbrowser.open(url)

    elif action_type == "folder":
        if not target:
            return
        state = load_json(STATE_FILE, {"current_folder": "root", "history": []})
        history = state.get("history", [])
        if state.get("current_folder", "root") != "root":
            history.append(state["current_folder"])
        state["history"] = history
        state["current_folder"] = target
        save_json(STATE_FILE, state)

        subprocess.Popen([sys.executable, DECK_MANAGER_PATH])

    elif action_type == "back":
        state = load_json(STATE_FILE, {"current_folder": "root", "history": []})
        history = state.get("history", [])
        if history:
            target_folder = history.pop()
        else:
            target_folder = "root"
        state["history"] = history
        state["current_folder"] = target_folder
        save_json(STATE_FILE, state)

        subprocess.Popen([sys.executable, DECK_MANAGER_PATH])

    elif action_type == "home":
        state = load_json(STATE_FILE, {"current_folder": "root", "history": []})
        state["history"] = []
        state["current_folder"] = "root"
        save_json(STATE_FILE, state)

        subprocess.Popen([sys.executable, DECK_MANAGER_PATH])

    elif action_type == "action":
        handle_custom_action(target)


def main():
    if len(sys.argv) < 3:
        return

    action_type = sys.argv[1]

    # Slot-based lookup avoids Rainmeter / command-line escaping issues with special characters in URLs or paths
    if action_type == "run_slot" and len(sys.argv) >= 5:
        folder_id = sys.argv[2]
        try:
            row = int(sys.argv[3])
            col = int(sys.argv[4])
        except ValueError:
            return

        config = load_json(CONFIG_FILE, {"root": {"items": []}})
        items = config.get(folder_id, {}).get("items", [])
        for item in items:
            if item.get("row") == row and item.get("col") == col:
                execute_action(item.get("type", ""), item.get("target", ""))
                return
        return

    target = sys.argv[2]
    execute_action(action_type, target)


# --- Action Extension Registry ---
# To add a new action, define a function and register it in ACTIONS.
# The 'icon' key specifies the default image applied when selecting this action.

def do_mute_mic():
    # Placeholder: customize for your audio device / tool if needed
    pass


def do_empty_trash():
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", "Clear-RecycleBin -Force"])


def do_sleep_pc():
    subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])


ACTIONS = {
    "mute_mic": {
        "name": "Mute Microphone",
        "icon": "icon_mic.png",
        "func": do_mute_mic
    },
    "empty_trash": {
        "name": "Empty Trash",
        "icon": "icon_trash.png",
        "func": do_empty_trash
    },
    "sleep_pc": {
        "name": "Sleep PC",
        "icon": "icon_sleep.png",
        "func": do_sleep_pc
    }
}


def handle_custom_action(action_id):
    if action_id in ACTIONS:
        func = ACTIONS[action_id].get("func")
        if func:
            try:
                func()
            except Exception as e:
                print(f"Error executing action {action_id}: {e}")


if __name__ == "__main__":
    main()

