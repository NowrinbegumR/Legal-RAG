@echo off
echo ====================================
echo    Legal Flask AI Assistant Setup
echo ====================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ from https://python.org
    pause
    exit /b 1
)

:: Display Python version
echo Python version:
python --version
echo.

:: Check if virtual environment already exists
if exist "legal\Scripts\activate.bat" (
    echo Virtual environment 'legal' already exists.
    echo.
) else (
    echo Creating virtual environment 'legal'...
    python -m venv legal
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully!
    echo.
)

:: Activate virtual environment
echo Activating virtual environment...
call legal\Scripts\activate.bat

:: Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

:: Install requirements
echo Installing Python dependencies...
pip install -r req.txt

echo 
echo         Setup Complete!
echo

:: Check if Ollama is installed
ollama --version >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Ollama is not installed or not in PATH
    echo Please install Ollama from https://ollama.ai
    echo After installation, run: ollama pull deepseek-r1:32b
    echo.
) else (
    echo Ollama version:
    ollama --version
    echo.
    echo Checking if DeepSeek-R1 model is available...
    ollama list | findstr "deepseek-r1" >nul 2>&1
    if %errorlevel% neq 0 (
        echo DeepSeek-R1 model not found. Would you like to download it now?
        echo This may take several minutes depending on your internet connection.
        set /p download_model="Download deepseek-r1:32b model? (y/N): "
        if /i "!download_model!"=="y" (
            echo Downloading DeepSeek-R1 model...
            ollama pull deepseek-r1:32b
        ) else (
            echo Skipping model download. You can download it later with:
            echo ollama pull deepseek-r1:32b
        )
    ) else (
        echo ✓ DeepSeek-R1 model is available
    )
)

echo 
echo           Next Steps:
echo 
echo 1. Start Ollama server (if not running):
echo    ollama serve
echo.
echo 2. Start the FastAPI application:
echo    python app.py
echo.
echo 3. Open your browser to:
echo    http://127.0.0.1:8000
echo.
echo 4. For CLI usage, run:
echo    python legal_assistant.py
echo.
echo 
echo       Additional Commands:
echo 
echo • Populate Qdrant database:
echo   python Qdrant_embeding.py
echo.
echo • Test standalone assistant:
echo   python standalone_legal_assistant.py
echo.
echo Virtual environment is now active.
echo To deactivate later, run: deactivate
echo.

pause