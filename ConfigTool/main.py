import importlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import uuid
import webbrowser

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_no_cache_headers(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path == "/" or path.endswith((".html", ".js", ".css")):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
        response.headers["Pragma"] = "no-cache"
    return response

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_FILE = os.path.join(BASE_DIR, "deck_config.json")
ICONS_DIR = os.path.join(BASE_DIR, "Icons")
STATE_FILE = os.path.join(BASE_DIR, "current_state.json")
SCRIPTS_DIR = os.path.join(BASE_DIR, "Scripts")

os.makedirs(ICONS_DIR, exist_ok=True)

last_heartbeat = time.time()


@app.get("/api/heartbeat")
def heartbeat():
    global last_heartbeat
    last_heartbeat = time.time()
    return {"status": "ok"}


def monitor_heartbeat():
    # Wait 10 seconds initially to allow the browser to open and load the page
    time.sleep(10)
    while True:
        time.sleep(2)
        if time.time() - last_heartbeat > 30:
            print("Heartbeat lost for 30 seconds. Shutting down server...")
            os._exit(0)


@app.on_event("startup")
def startup_event():
    global last_heartbeat
    last_heartbeat = time.time()

    if os.environ.get("VIRTUAL_ICON_DECK_NO_BROWSER") != "1":
        def open_browser():
            time.sleep(1)
            webbrowser.open("http://127.0.0.1:8000")

        threading.Thread(target=open_browser, daemon=True).start()
    if os.environ.get("VIRTUAL_ICON_DECK_NO_AUTO_EXIT") != "1":
        threading.Thread(target=monitor_heartbeat, daemon=True).start()


class DeckConfig(BaseModel):
    config: dict


class FaviconRequest(BaseModel):
    url: str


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


def sanitize_filename_part(name: str, fallback: str = "icon") -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", name).strip(". ")
    return cleaned[:60] if cleaned else fallback


def normalize_http_url(raw_url: str) -> str:
    url = raw_url.strip()
    if not url:
        raise HTTPException(status_code=400, detail="URL is empty")
    if "://" not in url:
        url = "https://" + url
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        raise HTTPException(status_code=400, detail="Invalid HTTP/HTTPS URL")
    return url


def save_resized_icon(image_bytes: bytes, dest_path: str):
    from PIL import Image

    image = Image.open(io.BytesIO(image_bytes))
    image = image.convert("RGBA")
    image = image.resize((80, 80), Image.Resampling.LANCZOS)
    image.save(dest_path, format="PNG")


@app.get("/api/config")
def get_config():
    return load_json(CONFIG_FILE, {"root": {"items": []}})


@app.post("/api/config")
def update_config(data: DeckConfig):
    save_json(CONFIG_FILE, data.config)
    # Trigger DeckManager to update Rainmeter
    deck_manager_path = os.path.join(SCRIPTS_DIR, "DeckManager.py")
    subprocess.Popen([sys.executable, deck_manager_path])
    return {"status": "success"}


@app.post("/api/upload_icon")
async def upload_icon(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")

    base_name = sanitize_filename_part(os.path.splitext(os.path.basename(file.filename))[0])
    saved_filename = f"{uuid.uuid4().hex[:8]}_{base_name}.png"
    file_location = os.path.join(ICONS_DIR, saved_filename)
    content = await file.read()

    try:
        save_resized_icon(content, file_location)
    except ImportError:
        with open(file_location, "wb") as buffer:
            buffer.write(content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image processing: {str(e)}")

    return {"filename": saved_filename}


@app.post("/api/fetch_favicon")
def fetch_favicon(req: FaviconRequest):
    url = normalize_http_url(req.url)
    parsed = urllib.parse.urlparse(url)
    hostname = parsed.hostname or ""
    if not hostname:
        raise HTTPException(status_code=400, detail="Could not parse hostname from URL")

    candidates = [
        f"https://www.google.com/s2/favicons?domain={urllib.parse.quote(hostname)}&sz=128",
        f"{parsed.scheme}://{parsed.netloc}/favicon.ico",
    ]

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) VirtualIconDeck/1.0"}
    safe_host = sanitize_filename_part(hostname, "web")
    icon_filename = f"{uuid.uuid4().hex[:8]}_{safe_host}.png"
    out_icon_path = os.path.join(ICONS_DIR, icon_filename)

    last_error = None
    for candidate_url in candidates:
        try:
            request = urllib.request.Request(candidate_url, headers=headers)
            with urllib.request.urlopen(request, timeout=6) as resp:
                data = resp.read()
                if not data:
                    continue
                save_resized_icon(data, out_icon_path)
                return {
                    "icon": icon_filename,
                    "url": url,
                    "hostname": hostname,
                    "fallback": False,
                }
        except Exception as e:
            last_error = str(e)
            continue

    # Fallback to default web icon if remote favicon could not be retrieved
    default_web_icon = "icon_web.png" if os.path.exists(os.path.join(ICONS_DIR, "icon_web.png")) else ""
    return {
        "icon": default_web_icon,
        "url": url,
        "hostname": hostname,
        "fallback": True,
        "detail": last_error or "Favicon could not be fetched",
    }


@app.post("/api/parse_shortcut")
async def parse_shortcut(file: UploadFile = File(...)):
    lower_name = (file.filename or "").lower()
    if not (lower_name.endswith(".lnk") or lower_name.endswith(".exe") or lower_name.endswith(".url")):
        raise HTTPException(status_code=400, detail="Not a .lnk, .exe, or .url file")

    name = os.path.splitext(os.path.basename(file.filename))[0]
    ext = os.path.splitext(lower_name)[1]

    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tf:
        tf.write(await file.read())
        temp_file = tf.name

    safe_name = sanitize_filename_part(name, "shortcut")
    icon_filename = f"{uuid.uuid4().hex[:8]}_{safe_name}.png"
    out_icon_path = os.path.join(ICONS_DIR, icon_filename)

    ps_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parse_shortcut.ps1")

    try:
        result = subprocess.run(
            ["powershell", "-ExecutionPolicy", "Bypass", "-File", ps_script, temp_file, out_icon_path],
            capture_output=True,
        )

        # Manually decode stdout using utf-8 with replace to avoid UnicodeDecodeError on Japanese paths
        stdout_text = result.stdout.decode("utf-8", errors="replace")

        # PowerShell might output multiple lines; the last non-empty one is the target path
        lines = [line.strip() for line in stdout_text.split("\n") if line.strip()]
        target_path = lines[-1] if lines else ""

        if os.path.exists(out_icon_path):
            try:
                from PIL import Image

                image = Image.open(out_icon_path)
                image = image.convert("RGBA")

                # Crop to content bounding box to remove excess transparent padding from SHGetImageList
                bbox = image.getbbox()
                if bbox:
                    left, upper, right, lower = bbox
                    w = right - left
                    h = lower - upper
                    size = max(w, h)
                    cx = left + w // 2
                    cy = upper + h // 2
                    image = image.crop((cx - size // 2, cy - size // 2, cx + size // 2, cy + size // 2))

                image = image.resize((80, 80), Image.Resampling.LANCZOS)
                image.save(out_icon_path, format="PNG")
            except Exception:
                pass
        else:
            icon_filename = ""
    finally:
        try:
            os.remove(temp_file)
        except Exception:
            pass

    suggested_type = "web" if target_path.lower().startswith(("http://", "https://")) else "shortcut"

    return {
        "name": name,
        "target": target_path,
        "icon": icon_filename,
        "suggested_type": suggested_type,
    }


@app.get("/api/actions")
def get_actions():
    if SCRIPTS_DIR not in sys.path:
        sys.path.append(SCRIPTS_DIR)

    try:
        import ActionHandler

        # Reload in case the user edited ActionHandler.py while the server was running
        importlib.reload(ActionHandler)

        actions_list = []
        for action_id, data in ActionHandler.ACTIONS.items():
            actions_list.append({
                "id": action_id,
                "name": data.get("name", action_id),
                "icon": data.get("icon", ""),
            })
        return actions_list
    except Exception:
        return []


app.mount("/Icons", StaticFiles(directory=ICONS_DIR), name="icons")

# Serve the static files of the frontend if available
frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend", "dist")
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)

