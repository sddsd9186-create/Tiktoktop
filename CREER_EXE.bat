@echo off
cd /d "%~dp0"
echo ==========================================
echo       CREATION DE TikTokTop3.exe
echo ==========================================
echo.

py -m pip install --upgrade pip
if errorlevel 1 goto error

py -m pip install -r requirements.txt
if errorlevel 1 goto error

py -m pip install pyinstaller
if errorlevel 1 goto error

py -m PyInstaller --noconfirm --clean --onefile --windowed --name TikTokTop3 --collect-all TikTokLive app.py
if errorlevel 1 goto error

echo.
echo SUCCES !
echo Ton application est ici :
echo %CD%\dist\TikTokTop3.exe
echo.
pause
exit /b 0

:error
echo.
echo Une erreur est survenue pendant la creation.
echo Verifie ta connexion Internet et que Python est installe.
pause
exit /b 1
