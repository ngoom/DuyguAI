@echo off
title DuyguAI V3.0 - Kurulum

cd /d "%~dp0"

echo ============================================
echo DUYGUAI V3.0 - KURULUM
echo ============================================

py -3.12 --version

if errorlevel 1 (
    echo Python 3.12 bulunamadi.
    echo Lutfen Python 3.12 yukleyin.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
)

if errorlevel 1 goto error

".venv\Scripts\python.exe" -m pip install --upgrade pip

if errorlevel 1 goto error

set /p TORCH_VERSION=<torch_version.txt

echo PyTorch CPU kuruluyor...

".venv\Scripts\python.exe" -m pip install "torch==%TORCH_VERSION%" --index-url https://download.pytorch.org/whl/cpu

if errorlevel 1 goto error

echo Diger kutuphaneler kuruluyor...

".venv\Scripts\python.exe" -m pip install -r requirements.txt

if errorlevel 1 goto error

".venv\Scripts\python.exe" -m pip check

if errorlevel 1 goto error

echo.
echo KURULUM BASARIYLA TAMAMLANDI.
echo RUN_DUYGUAI.bat dosyasini calistirabilirsiniz.

pause
exit /b 0

:error
echo.
echo Kurulum sirasinda hata olustu.
pause
exit /b 1