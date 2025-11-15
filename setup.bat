@echo off
REM Script batch để chạy setup_environment.py trên Windows
echo ========================================
echo Multilingual Voice Studio - Setup
echo ========================================
echo.

REM Kiểm tra Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Loi: Python chua duoc cai dat hoac khong co trong PATH
    echo Vui long cai dat Python 3.8+ tu https://www.python.org/
    pause
    exit /b 1
)

echo Dang chay script cai dat...
echo.

python setup_environment.py

echo.
echo ========================================
pause

