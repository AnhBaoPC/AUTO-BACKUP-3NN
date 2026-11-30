@echo off
chcp 65001 >nul
cd /d "%~dp0"
title BUILD PORTABLE EXE - BY ANH BAO PC

echo [1/4] Dang kiem tra file ma nguon AutoBackup_Pro.py...
if not exist "AutoBackup_Pro.py" (
    echo [LOI] Khong tim thay file AutoBackup_Pro.py!
    pause
    exit /b 1
)

echo [2/4] Dang kiem tra Python, PyInstaller va Icon...
set "PY_CMD="
python --version >nul 2>&1 && set "PY_CMD=python"
if "%PY_CMD%"=="" py --version >nul 2>&1 && set "PY_CMD=py"
if "%PY_CMD%"=="" (
    echo [LOI] May tinh chua cai Python!
    pause
    exit /b 1
)

%PY_CMD% -m PyInstaller --version >nul 2>&1 || %PY_CMD% -m pip install pyinstaller

:: Tu dong chuyen logo.png sang app_icon.ico neu chua co file .ico
if not exist "app_icon.ico" (
    if exist "logo.png" (
        echo Dang tu dong chuyen logo.png sang app_icon.ico chuan da kich thuoc...
        %PY_CMD% -c "import PIL" >nul 2>&1 || %PY_CMD% -m pip install pillow
        %PY_CMD% -c "from PIL import Image; img=Image.open('logo.png').convert('RGBA'); img.save('app_icon.ico', format='ICO', sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])"
    )
)

set "ICON_ARGS="
if exist "app_icon.ico" (
    echo [OK] Da nhan dien icon rieng: app_icon.ico
    set "ICON_ARGS=--icon "app_icon.ico" --add-data "app_icon.ico;.""
) else (
    echo [LUU Y] Khong thay app_icon.ico hay logo.png, se dung icon mac dinh.
)

for /f "tokens=2 delims==" %%V in ('findstr /b /c:"APP_VERSION =" AutoBackup_Pro.py') do set "RAW_VER=%%V"
set "CLEAN_VER=%RAW_VER:"=%"
set "CLEAN_VER=%CLEAN_VER: =%"
set "VER_COMMA=%CLEAN_VER:.=,%,0"

echo [3/4] Tao thong tin ban quyen & dong goi file Portable EXE...
(
echo VSVersionInfo^(
echo   ffi=FixedFileInfo^(filevers=^(%VER_COMMA%^), prodvers=^(%VER_COMMA%^), mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=^(0, 0^)^),
echo   kids=[StringFileInfo^([StringTable^('040904B0', [
echo     StringStruct^('CompanyName', 'ANH BAO PC'^),
echo     StringStruct^('FileDescription', 'Auto Backup Pro - Cong Cu Sao Luu Du Lieu'^),
echo     StringStruct^('FileVersion', '%CLEAN_VER%'^),
echo     StringStruct^('InternalName', 'AutoBackup_Pro'^),
echo     StringStruct^('OriginalFilename', 'AutoBackup_Pro.exe'^),
echo     StringStruct^('ProductName', 'Auto Backup Pro by ANH BAO PC'^),
echo     StringStruct^('ProductVersion', '%CLEAN_VER%'^)
echo   ]^)]^), VarFileInfo^([VarStruct^('Translation', [1033, 1200]^)]^)]
echo ^)
) > "version_info.txt"

%PY_CMD% -m PyInstaller --noconfirm --onefile --windowed --noupx --clean %ICON_ARGS% --version-file "version_info.txt" --name "AutoBackup_Pro" "AutoBackup_Pro.py"
if errorlevel 1 (
    echo [LOI] Dong goi that bai!
    pause
    exit /b 1
)

echo [4/4] Dang xuat file vao thu muc Release_Portable...
if not exist "Release_Portable" mkdir "Release_Portable"
copy /y "dist\AutoBackup_Pro.exe" "Release_Portable\AutoBackup_Pro.exe" >nul

(
echo {
echo   "version": "%CLEAN_VER%",
echo   "exe_url": "https://raw.githubusercontent.com/AnhBaoPC/AUTO-BACKUP-3NN/main/AutoBackup_Pro.exe",
echo   "changelog": "- Cap nhat phien ban Auto Backup Pro v%CLEAN_VER% - BY ANH BAO PC."
echo }
) > "Release_Portable\version.json"

rmdir /s /q build dist 2>nul
del /q AutoBackup_Pro.spec version_info.txt 2>nul

echo ========================================================
echo  [THANH CONG] Da xuat du 2 file trong Release_Portable:
echo   1. AutoBackup_Pro.exe (v%CLEAN_VER% - Da gan icon rieng)
echo   2. version.json
echo ========================================================
pause