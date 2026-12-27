@echo off
setlocal
chcp 65001 >nul

set "PROJECT_DIR=%~dp0"
if "%PROJECT_DIR:~-1%"=="\" set "PROJECT_DIR=%PROJECT_DIR:~0,-1%"

echo ========================================
echo  Virtual Icon Deck Setup
echo ========================================
echo.

echo [1/4] Installing Python dependencies...
pip install -r "%PROJECT_DIR%\requirements.txt"
if errorlevel 1 (
    echo Failed to install Python dependencies. Make sure Python and pip are installed.
    pause
    exit /b 1
)

echo.
echo [2/4] Preparing deck_config.json...
if not exist "%PROJECT_DIR%\deck_config.json" (
    copy "%PROJECT_DIR%\deck_config.example.json" "%PROJECT_DIR%\deck_config.json" >nul
    echo Created deck_config.json from deck_config.example.json.
) else (
    echo Existing deck_config.json found. Skipping copy.
)

echo.
echo [3/4] Installing Rainmeter skin...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$docs = [Environment]::GetFolderPath('MyDocuments');" ^
    "$dest = Join-Path $docs 'Rainmeter\Skins\VirtualIconDeck';" ^
    "New-Item -ItemType Directory -Force -Path $dest | Out-Null;" ^
    "Copy-Item -Path (Join-Path '%PROJECT_DIR%' 'RainmeterSkin\VirtualIconDeck\*') -Destination $dest -Recurse -Force;" ^
    "$varsFile = Join-Path $dest '@Resources\Variables.inc';" ^
    "$content = Get-Content -Path $varsFile -Raw -Encoding UTF8;" ^
    "$content = $content -replace '(?m)^ProjectDir=.*$', ('ProjectDir=' + '%PROJECT_DIR%');" ^
    "Set-Content -Path $varsFile -Value $content -Encoding UTF8;" ^
    "Write-Host ('Installed Rainmeter skin to: ' + $dest)"

echo.
echo [4/4] Generating initial deck layout...
python "%PROJECT_DIR%\Scripts\DeckManager.py"

echo.
echo Setup complete!
echo Open Rainmeter, click "Refresh All", and load "VirtualIconDeck\Main.ini".
echo Click the gear icon on the skin (or run ConfigTool\run.bat) to customize your deck.
echo.
pause
