@echo off
echo ==================================
echo Multi-PDF RAG Chatbot Setup
echo ==================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment exists
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if requirements are installed
echo Checking dependencies...
python -c "import chainlit" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo [OK] Dependencies installed
) else (
    echo [OK] Dependencies already installed
)

REM Create necessary directories
echo Creating directories...
if not exist "data\" mkdir data
if not exist "extracted_content\" mkdir extracted_content
echo [OK] Directories created

REM Check Tesseract
echo Checking Tesseract OCR...
tesseract --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Tesseract OCR not found
    echo Please install from: https://github.com/UB-Mannheim/tesseract/wiki
    echo Add Tesseract to your PATH after installation
    pause
    exit /b 1
) else (
    echo [OK] Tesseract OCR installed
)

echo.
echo ==================================
echo Setup Complete!
echo ==================================
echo.
echo Starting Chainlit application...
echo.

REM Start the application
chainlit run app.py -w

pause