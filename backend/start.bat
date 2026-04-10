@echo off
echo Starting AI Music Transcriber Backend...
echo.

REM 检查虚拟环境是否存在
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
    echo Activating virtual environment...
    venv\Scripts\activate
    echo.
    echo Installing dependencies...
    pip install -r requirements.txt
) else (
    echo Activating virtual environment...
    venv\Scripts\activate
)

echo.
echo Starting server...
python run.py

pause