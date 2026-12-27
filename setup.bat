@echo off
setlocal
chcp 65001 >nul

set "PROJECT_DIR=%~dp0"
if "%PROJECT_DIR:~-1%"=="\" set "PROJECT_DIR=%PROJECT_DIR:~0,-1%"

echo ========================================
echo  Virtual Icon Deck Setup
echo ========================================
echo.

echo [1/3] Installing Python dependencies...
pip install -r "%PROJECT_DIR%\requirements.txt"
if errorlevel 1 (
    echo Failed to install Python dependencies. Make sure Python and pip are installed.
    pause
    exit /b 1
)

echo.
echo [2/3] Installing Rainmeter skin and preparing configuration...
python "%PROJECT_DIR%\Scripts\SetupSkin.py"
if errorlevel 1 (
    echo Failed to install Rainmeter skin.
    pause
    exit /b 1
)

echo.
echo [3/3] Setup complete!
echo Open Rainmeter, click "Refresh All", and load "VirtualIconDeck\Main.ini".
echo Click the gear icon on the skin (or run ConfigTool\run.bat) to customize your deck.
echo.
pause
