import os
import re
import shutil
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(BASE_DIR, "Scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import DeckManager


def read_text_auto(path: str) -> str:
    raw = open(path, "rb").read()
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        return raw.decode("utf-16")
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig")
    return raw.decode("utf-8")


def write_utf16_le_bom(path: str, text: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Normalize line endings to CRLF for Windows / Rainmeter
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\r\n")
    with open(path, "wb") as f:
        f.write(b"\xff\xfe" + normalized.encode("utf-16-le"))


def install_skin() -> str:
    src_skin_dir = os.path.join(BASE_DIR, "RainmeterSkin", "VirtualIconDeck")
    dest_skin_dir = os.environ.get("VIRTUAL_ICON_DECK_SKIN_DIR")
    if not dest_skin_dir:
        dest_skin_dir = os.path.join(
            DeckManager.get_documents_dir(), "Rainmeter", "Skins", "VirtualIconDeck"
        )

    for root, _, files in os.walk(src_skin_dir):
        rel_dir = os.path.relpath(root, src_skin_dir)
        target_dir = dest_skin_dir if rel_dir == "." else os.path.join(dest_skin_dir, rel_dir)
        os.makedirs(target_dir, exist_ok=True)

        for filename in files:
            src_file = os.path.join(root, filename)
            dest_file = os.path.join(target_dir, filename)
            lower = filename.lower()

            if lower.endswith((".ini", ".inc")):
                content = read_text_auto(src_file)
                if lower == "variables.inc":
                    content = re.sub(
                        r"(?m)^ProjectDir=.*$",
                        lambda _: f"ProjectDir={BASE_DIR}",
                        content,
                    )
                write_utf16_le_bom(dest_file, content)
            else:
                shutil.copy2(src_file, dest_file)

    return dest_skin_dir


def main():
    config_path = os.path.join(BASE_DIR, "deck_config.json")
    example_path = os.path.join(BASE_DIR, "deck_config.example.json")
    if not os.path.exists(config_path) and os.path.exists(example_path):
        shutil.copy2(example_path, config_path)
        print("Created deck_config.json from deck_config.example.json.")

    dest_skin_dir = install_skin()
    print(f"Installed Rainmeter skin (UTF-16 LE) to: {dest_skin_dir}")

    DeckManager.generate_meters()
    print("Generated Meters.inc and refreshed Rainmeter.")


if __name__ == "__main__":
    main()
