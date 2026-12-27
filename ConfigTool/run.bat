@echo off
cd /d "%~dp0"
python -c "import fastapi, uvicorn, multipart, PIL" >nul 2>&1
if errorlevel 1 (
    pip install -r ..\requirements.txt
)
python main.py


