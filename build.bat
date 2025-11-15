@echo off
REM Script batch để build app
echo ========================================
echo Multilingual Voice Studio - Build Script
echo ========================================
echo.

REM Kiểm tra Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Loi: Python chua duoc cai dat hoac khong co trong PATH
    pause
    exit /b 1
)

echo Chon phuong phap build:
echo 1. Nuitka (khuyen nghi - nhanh, nho hon)
echo 2. cx_Freeze (backup - de cau hinh)
echo 3. Thoat
echo.

set /p choice="Nhap lua chon (1/2/3): "

if "%choice%"=="1" (
    echo.
    echo Dang build voi Nuitka...
    echo.
    python build_nuitka.py
) else if "%choice%"=="2" (
    echo.
    echo Dang build voi cx_Freeze...
    echo.
    echo Cai dat cx_Freeze neu chua co:
    pip install cx_Freeze
    echo.
    echo Dang build...
    python build_cxfreeze_setup.py build
    echo.
    echo Build hoan thanh! Kiem tra thu muc build_output/cxfreeze/
) else (
    echo Da huy build.
    exit /b 0
)

echo.
echo ========================================
pause

