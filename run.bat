@echo off
chcp 65001 >nul
title Trading P&L Dashboard

echo.
echo  ================================================
echo   📊 Trading P^&L Dashboard
echo  ================================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  ❌ ไม่พบ Python กรุณาติดตั้งก่อน
    echo     https://www.python.org/downloads/
    pause
    exit /b 1
)

:: Install dependencies if needed
echo  🔧 ตรวจสอบ dependencies...
python -m pip install pandas openpyxl --quiet --break-system-packages 2>nul
python -m pip install pandas openpyxl --quiet 2>nul

:: Find xlsx file
set XLSX_FILE=ReportHistory-8064163.xlsx
if not exist "%XLSX_FILE%" (
    echo  ⚠️  ไม่พบไฟล์ %XLSX_FILE%
    echo     กรุณาวางไฟล์ .xlsx ไว้ในโฟลเดอร์เดียวกัน
    echo.
    set /p XLSX_FILE="  ระบุชื่อไฟล์: "
)

if not exist "%XLSX_FILE%" (
    echo  ❌ ไม่พบไฟล์ %XLSX_FILE%
    pause
    exit /b 1
)

echo  📁 ไฟล์: %XLSX_FILE%
echo  🌐 URL:  http://localhost:8764
echo  🔄 กดปุ่ม 'Reload File' เพื่อโหลดข้อมูลใหม่
echo  ⛔ กด Ctrl+C เพื่อปิด
echo  ================================================
echo.

python run_dashboard.py "%XLSX_FILE%"

pause