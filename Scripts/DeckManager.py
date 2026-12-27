import ctypes
import json
import os
import subprocess

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_FILE = os.path.join(BASE_DIR, "deck_config.json")
STATE_FILE = os.path.join(BASE_DIR, "current_state.json")
SCRIPTS_DIR = os.path.join(BASE_DIR, "Scripts")
ICONS_DIR = os.path.join(BASE_DIR, "Icons")


def get_documents_dir() -> str:
    """Resolve the user's Windows Documents directory (supports OneDrive redirection)."""
    if os.name == "nt":
        try:
            buf = ctypes.create_unicode_buffer(260)
            # CSIDL_PERSONAL = 5 (My Documents)
            if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value:
                return buf.value
        except Exception:
            pass
    return os.path.join(os.path.expanduser("~"), "Documents")


def resolve_meters_inc() -> str:
    skin_dir = os.environ.get("VIRTUAL_ICON_DECK_SKIN_DIR")
    if not skin_dir:
        skin_dir = os.path.join(get_documents_dir(), "Rainmeter", "Skins", "VirtualIconDeck")
    return os.path.join(skin_dir, "@Resources", "Meters.inc")


def resolve_rainmeter_exe() -> str:
    env_exe = os.environ.get("RAINMETER_EXE")
    if env_exe and os.path.exists(env_exe):
        return env_exe

    candidates = [
        r"C:\Program Files\Rainmeter\Rainmeter.exe",
        r"C:\Program Files (x86)\Rainmeter\Rainmeter.exe",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Rainmeter", "Rainmeter.exe"),
    ]
    for path in candidates:
        if path and os.path.exists(path):
            return path
    return candidates[0]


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


def escape_rainmeter_text(text: str) -> str:
    return str(text or "").replace('"', "'")


def generate_meters():
    config = load_json(CONFIG_FILE, {"root": {"items": []}})
    state = load_json(STATE_FILE, {"current_folder": "root"})

    current_folder = state.get("current_folder", "root")
    folder_data = config.get(current_folder, {"items": []})
    items = folder_data.get("items", [])

    # Create a grid lookup
    grid = {}
    for item in items:
        grid[(item.get("row", 0), item.get("col", 0))] = item

    # If not in root, place fixed "Home" button at (0,0) and "Back" at (0,1)
    if current_folder != "root":
        grid[(0, 0)] = {
            "id": "btn_home",
            "type": "home",
            "name": "Home",
            "icon": "icon_home.png",
            "target": "root",
            "row": 0,
            "col": 0,
        }
        grid[(0, 1)] = {
            "id": "btn_back",
            "type": "back",
            "name": "Back",
            "icon": "icon_back.png",
            "target": "root",
            "row": 0,
            "col": 1,
        }

    action_handler_path = os.path.join(SCRIPTS_DIR, "ActionHandler.py")
    meters_content = []

    # Define style for icons and text
    meters_content.append("""
[styleDeckIcon]
W=80
H=80
AntiAlias=1
PreserveAspectRatio=1

[styleDeckText]
W=108
H=18
StringAlign=Center
FontColor=#FontColor#
FontSize=11
FontFace=#FontName#
AntiAlias=1
ClipString=1
""")

    columns = 9
    rows = 4

    for r in range(rows):
        for c in range(columns):
            item = grid.get((r, c))

            # Always draw the normal background (frame)
            meters_content.append(f'''
[MeterBgNormal_{r}_{c}]
Meter=Shape
X=(#PaddingX# + (#ButtonSize# + #GapX#) * {c})
Y=(#PaddingY# + (#ButtonSize# + #GapY#) * {r})
Shape=Rectangle 0,0,#ButtonSize#,#ButtonSize#,16 | Fill Color 255,255,255,15 | Stroke Color 255,255,255,40 | StrokeWidth 1
UpdateDivider=-1
''')

            if item:
                item_type = item.get("type", "")
                if item_type in ("home", "back"):
                    run_param = f'python "{action_handler_path}" {item_type} "root"'
                else:
                    # Pass slot coordinates so URLs/paths with special characters (#, &, quotes) are never corrupted
                    safe_folder = current_folder.replace('"', "")
                    run_param = f'python "{action_handler_path}" run_slot "{safe_folder}" {r} {c}'

                icon_name = item.get("icon", "")
                icon_path = os.path.join(ICONS_DIR, icon_name) if icon_name else ""
                display_name = escape_rainmeter_text(item.get("name", ""))

                meters_content.append(f'''
[MeasureRunAction_{r}_{c}]
Measure=Plugin
Plugin=RunCommand
Parameter={run_param}
State=Hide

[MeterBgHover_{r}_{c}]
Meter=Shape
X=(#PaddingX# + (#ButtonSize# + #GapX#) * {c})
Y=(#PaddingY# + (#ButtonSize# + #GapY#) * {r})
Shape=Rectangle 0,0,#ButtonSize#,#ButtonSize#,16 | Fill Color 255,255,255,30 | Stroke Color 255,255,255,80 | StrokeWidth 1
Hidden=1

[MeterIcon_{r}_{c}]
Meter=Image
MeterStyle=styleDeckIcon
X=(#PaddingX# + (#ButtonSize# + #GapX#) * {c} + 18)
Y=(#PaddingY# + (#ButtonSize# + #GapY#) * {r} + 8)
ImageName="{icon_path}"
UpdateDivider=-1

[MeterText_{r}_{c}]
Meter=String
MeterStyle=styleDeckText
X=(#PaddingX# + (#ButtonSize# + #GapX#) * {c} + (#ButtonSize# / 2))
Y=(#PaddingY# + (#ButtonSize# + #GapY#) * {r} + 92)
Text="{display_name}"
UpdateDivider=-1

[MeterHitBox_{r}_{c}]
Meter=Image
X=(#PaddingX# + (#ButtonSize# + #GapX#) * {c})
Y=(#PaddingY# + (#ButtonSize# + #GapY#) * {r})
W=#ButtonSize#
H=#ButtonSize#
SolidColor=0,0,0,1
LeftMouseUpAction=[!CommandMeasure MeasureRunAction_{r}_{c} "Run"]
MouseOverAction=[!HideMeter MeterBgNormal_{r}_{c}][!ShowMeter MeterBgHover_{r}_{c}][!Redraw]
MouseLeaveAction=[!ShowMeter MeterBgNormal_{r}_{c}][!HideMeter MeterBgHover_{r}_{c}][!Redraw]
''')

    meters_inc = resolve_meters_inc()
    os.makedirs(os.path.dirname(meters_inc), exist_ok=True)
    with open(meters_inc, "w", encoding="utf-16-le") as f:
        f.write("\ufeff" + "\n".join(meters_content))

    # Refresh Rainmeter Skin
    rainmeter_exe = resolve_rainmeter_exe()
    if os.path.exists(rainmeter_exe):
        try:
            subprocess.run([rainmeter_exe, "!Refresh", "VirtualIconDeck"])
        except Exception as e:
            print(f"Failed to refresh Rainmeter: {e}")


if __name__ == "__main__":
    generate_meters()

