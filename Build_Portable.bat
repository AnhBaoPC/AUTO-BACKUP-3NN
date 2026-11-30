@echo off
chcp 65001 >nul
title BUILD PORTABLE EXE - BY ANH BAO PC

python -m PyInstaller --version >nul 2>&1 || pip install pyinstaller

echo [1/2] Dang dong goi thanh file Portable EXE duy nhat...
python -m PyInstaller --noconfirm --onefile --windowed --clean --name "AutoBackup_Pro" "AutoBackup_Pro.py"

echo [2/2] Dang xuat file Portable va tao manifest version.json...
if not exist "Release_Portable" mkdir "Release_Portable"
copy /y "dist\AutoBackup_Pro.exe" "Release_Portable\AutoBackup_Pro.exe" >nul

for /f "tokens=2 delims==" %%V in ('findstr /b /c:"APP_VERSION =" AutoBackup_Pro.py') do set "RAW_VER=%%V"
set "CLEAN_VER=%RAW_VER:"=%"
set "CLEAN_VER=%CLEAN_VER: =%"

(
echo {
echo   "version": "%CLEAN_VER%",
echo   "exe_url": "https://raw.githubusercontent.com/AnhBaoPC/AUTO-BACKUP-3NN/main/AutoBackup_Pro.exe",
echo   "changelog": "- Cap nhat phien ban moi Auto Backup Pro v%CLEAN_VER% - BY ANH BAO PC."
echo }
) > "Release_Portable\version.json"

rmdir /s /q build dist 2>nul
del /q AutoBackup_Pro.spec 2>nul

echo ========================================================
echo  HOAN TAT! Da xuat 2 file trong thu muc Release_Portable:
echo   1. AutoBackup_Pro.exe (v%CLEAN_VER%)
echo   2. version.json
echo ========================================================
pause