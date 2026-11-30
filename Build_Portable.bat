@echo off
chcp 65001 >nul
cd /d "%~dp0"
title BUILD PORTABLE EXE - USB-A.UTO-B.ACKUP-IT

set "BASE_NAME=USB-A.UTO-B.ACKUP-IT"
set "SRC_FILE=AutoBackup_Pro.py"
if exist "%BASE_NAME%.py" set "SRC_FILE=%BASE_NAME%.py"

echo [1/4] Dang kiem tra file ma nguon %SRC_FILE%...
if not exist "%SRC_FILE%" (
    echo [LOI] Khong tim thay file ma nguon %SRC_FILE%!
    pause
    exit /b 1
)

echo [2/4] Dang kiem tra Python, PyInstaller, Icon va Splash Loading...
set "PY_CMD="
python --version >nul 2>&1 && set "PY_CMD=python"
if "%PY_CMD%"=="" py --version >nul 2>&1 && set "PY_CMD=py"
if "%PY_CMD%"=="" (
    echo [LOI] May tinh chua cai Python!
    pause
    exit /b 1
)

%PY_CMD% -m PyInstaller --version >nul 2>&1 || %PY_CMD% -m pip install pyinstaller
%PY_CMD% -c "import pefile" >nul 2>&1 || %PY_CMD% -m pip install pefile
%PY_CMD% -c "import PIL" >nul 2>&1 || %PY_CMD% -m pip install pillow

if exist "logo.png" (
    %PY_CMD% -c "from PIL import Image; img=Image.open('logo.png').convert('RGBA'); img.save('app_icon.ico', format='ICO', sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])"
)

for /f "tokens=2 delims==" %%V in ('findstr /b /c:"APP_VERSION =" "%SRC_FILE%"') do set "RAW_VER=%%V"
set "CLEAN_VER=%RAW_VER:"=%"
set "CLEAN_VER=%CLEAN_VER: =%"
set "VER_COMMA=%CLEAN_VER:.=,%,0"
set "APP_EXE_NAME=%BASE_NAME%_v%CLEAN_VER%"

rem Tao anh Splash Loading hien thi ngay lap tuc khi bam mo file .exe
%PY_CMD% -c "from PIL import Image, ImageDraw; img=Image.new('RGB',(440,130),'#0f172a'); d=ImageDraw.Draw(img); d.rectangle([0,0,439,129],outline='#38bdf8',width=2); d.rectangle([0,0,439,6],fill='#2563eb'); d.text((28,32),'USB-A.UTO-B.ACKUP-IT  v%CLEAN_VER%',fill='#38bdf8'); d.text((28,64),'Dang khoi dong ung dung, vui long cho giay lat...',fill='#f8fafc'); d.text((28,92),'by ANH BAO IT 3NN',fill='#94a3b8'); img.save('splash_loading.png')" >nul 2>&1

set "ICON_ARGS="
if exist "app_icon.ico" (
    set "ICON_ARGS=--icon "app_icon.ico" --add-data "app_icon.ico;.""
    if exist "logo.png" set "ICON_ARGS=%ICON_ARGS% --add-data "logo.png;.""
)
if exist "splash_loading.png" (
    set "ICON_ARGS=%ICON_ARGS% --splash "splash_loading.png""
)

for /f "delims=" %%D in ('powershell -NoProfile -Command "Get-Date -Format 'dd/MM/yyyy HH:mm'"') do set "BUILD_DATE=%%D"

echo [3/4] Dang dong goi file %APP_EXE_NAME%.exe...
(
echo VSVersionInfo^(
echo   ffi=FixedFileInfo^(filevers=^(%VER_COMMA%^), prodvers=^(%VER_COMMA%^), mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=^(0, 0^)^),
echo   kids=[StringFileInfo^([StringTable^('040904B0', [
echo     StringStruct^('CompanyName', 'ANH BAO IT 3NN'^),
echo     StringStruct^('FileDescription', 'USB-A.UTO-B.ACKUP-IT v%CLEAN_VER%'^),
echo     StringStruct^('FileVersion', '%CLEAN_VER%'^),
echo     StringStruct^('InternalName', '%BASE_NAME%'^),
echo     StringStruct^('OriginalFilename', '%APP_EXE_NAME%.exe'^),
echo     StringStruct^('ProductName', '%BASE_NAME%'^),
echo     StringStruct^('ProductVersion', '%CLEAN_VER%'^)
echo   ]^)]^), VarFileInfo^([VarStruct^('Translation', [1033, 1200]^)]^)]
echo ^)
) > "version_info.txt"

set "EXCLUDES=--exclude-module unittest --exclude-module pydoc --exclude-module doctest --exclude-module tkinter.test --exclude-module xmlrpc --exclude-module ftplib --exclude-module imaplib --exclude-module poplib --exclude-module smtplib --exclude-module telnetlib --exclude-module sqlite3 --exclude-module multiprocessing --exclude-module lib2to3"

%PY_CMD% -m PyInstaller --noconfirm --onefile --windowed --noupx --clean %ICON_ARGS% %EXCLUDES% --version-file "version_info.txt" --name "%APP_EXE_NAME%" "%SRC_FILE%"
if errorlevel 1 (
    echo [LOI] Dong goi that bai!
    pause
    exit /b 1
)

echo [4/4] Dang xuat file vao Release_Portable...
if not exist "Release_Portable" mkdir "Release_Portable"
del /f /q "Release_Portable\%BASE_NAME%*.exe" 2>nul
copy /y "dist\%APP_EXE_NAME%.exe" "Release_Portable\%APP_EXE_NAME%.exe" >nul

(
echo {
echo   "version": "%CLEAN_VER%",
echo   "release_date": "%BUILD_DATE%",
echo   "exe_name": "%APP_EXE_NAME%.exe",
echo   "exe_url": "https://raw.githubusercontent.com/AnhBaoPC/AUTO-BACKUP-3NN/main/%APP_EXE_NAME%.exe",
echo   "changelog": "- Cap nhat %BASE_NAME% v%CLEAN_VER% (%BUILD_DATE%)."
echo }
) > "Release_Portable\version.json"

rmdir /s /q build dist 2>nul
del /q "%APP_EXE_NAME%.spec" version_info.txt splash_loading.png 2>nul

echo ========================================================
echo  [THANH CONG] Da xuat du 2 file trong Release_Portable:
echo   1. %APP_EXE_NAME%.exe
echo   2. version.json (Ngay: %BUILD_DATE%)
echo ========================================================
pause