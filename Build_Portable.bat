@echo off
chcp 65001 >nul
cd /d "%~dp0"
title BUILD PORTABLE EXE ^& AUTO PUSH GITHUB - USB-A.UTO-B.ACKUP-IT

set "BASE_NAME=USB-A.UTO-B.ACKUP-IT"
set "GITHUB_URL=https://github.com/AnhBaoPC/AUTO-BACKUP-3NN.git"
set "SRC_FILE=AutoBackup_Pro.py"
if exist "%BASE_NAME%.py" set "SRC_FILE=%BASE_NAME%.py"

echo [1/5] Dang kiem tra file ma nguon %SRC_FILE%...
if not exist "%SRC_FILE%" (
    echo [LOI] Khong tim thay file ma nguon %SRC_FILE%!
    pause
    exit /b 1
)

echo [2/5] Dang kiem tra Python, PyInstaller, Icon va Splash Loading...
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

rem Doc so phien ban APP_VERSION bang Python (khong bi loi BOM hay khoang trang)
set "CLEAN_VER="
for /f "delims=" %%V in ('%PY_CMD% -c "import re; m=re.search(r'APP_VERSION\s*=\s*[\x22\x27]([^\x22\x27]+)[\x22\x27]', open(r'%SRC_FILE%', encoding='utf-8-sig').read()); print(m.group(1).strip() if m else '')"') do set "CLEAN_VER=%%V"
if "%CLEAN_VER%"=="" (
    echo [LOI] Khong doc duoc APP_VERSION trong %SRC_FILE%! Hay kiem tra lai ban da dan va luu code vao %SRC_FILE% chua.
    pause
    exit /b 1
)

set "VER_COMMA=%CLEAN_VER:.=,%,0"
set "APP_EXE_NAME=%BASE_NAME%_v%CLEAN_VER%"

rem Tao bang Splash Loading lon (640x210) voi font Segoe UI ro net
(
echo import os
echo from PIL import Image, ImageDraw, ImageFont
echo W, H = 640, 210
echo img = Image.new^("RGB", ^(W, H^), "#0f172a"^)
echo d = ImageDraw.Draw^(img^)
echo d.rectangle^([0, 0, W - 1, H - 1], outline="#38bdf8", width=3^)
echo d.rectangle^([0, 0, W - 1, 10], fill="#2563eb"^)
echo def load_font^(path, size^):
echo     try:
echo         return ImageFont.truetype^(path, size^)
echo     except Exception:
echo         return ImageFont.load_default^(^)
echo f_title = load_font^(r"C:\Windows\Fonts\segoeuib.ttf", 24^)
echo f_sub = load_font^(r"C:\Windows\Fonts\segoeui.ttf", 16^)
echo f_brand = load_font^(r"C:\Windows\Fonts\segoeuib.ttf", 14^)
echo text_x = 34
echo if os.path.exists^("logo.png"^):
echo     try:
echo         ic = Image.open^("logo.png"^).convert^("RGBA"^).resize^(^(84, 84^), Image.LANCZOS^)
echo         img.paste^(ic, ^(30, 62^), ic^)
echo         text_x = 136
echo     except Exception:
echo         pass
echo d.text^(^(text_x, 42^), "USB-A.UTO-B.ACKUP-IT   v%CLEAN_VER%", fill="#38bdf8", font=f_title^)
echo d.text^(^(text_x, 96^), "Đang khởi động ứng dụng, vui lòng chờ giây lát...", fill="#f8fafc", font=f_sub^)
echo d.text^(^(text_x, 146^), "✦  by ANH BAO IT 3NN", fill="#94a3b8", font=f_brand^)
echo img.save^("splash_loading.png"^)
) > "_make_splash.py"

%PY_CMD% "_make_splash.py" >nul 2>&1
del /q "_make_splash.py" 2>nul

set "ICON_ARGS="
if exist "app_icon.ico" (
    set "ICON_ARGS=--icon "app_icon.ico" --add-data "app_icon.ico;.""
    if exist "logo.png" set "ICON_ARGS=%ICON_ARGS% --add-data "logo.png;.""
)
if exist "splash_loading.png" (
    set "ICON_ARGS=%ICON_ARGS% --splash "splash_loading.png""
)

for /f "delims=" %%D in ('powershell -NoProfile -Command "Get-Date -Format 'dd/MM/yyyy HH:mm'"') do set "BUILD_DATE=%%D"

echo [3/5] Dang dong goi file %APP_EXE_NAME%.exe...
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

echo [4/5] Dang xuat file vao Release_Portable...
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

echo [5/5] Dang tu dong day 2 file len GitHub (AnhBaoPC/AUTO-BACKUP-3NN)...
git --version >nul 2>&1
if errorlevel 1 (
    echo [CANH BAO] May chua cai Git. Ban hay up thu cong 2 file trong Release_Portable len GitHub.
    pause
    exit /b 0
)

set "GIT_TMP=%TEMP%\git_push_autobackup_%RANDOM%"
if exist "%GIT_TMP%" rmdir /s /q "%GIT_TMP%"

git clone --depth 1 --branch main "%GITHUB_URL%" "%GIT_TMP%"
if errorlevel 1 (
    echo [LOI] Khong ket noi duoc toi GitHub! Kiem tra mang hoac quyen dang nhap Git.
    pause
    exit /b 1
)

pushd "%GIT_TMP%"
del /f /q "%BASE_NAME%*.exe" 2>nul
copy /y "%~dp0Release_Portable\%APP_EXE_NAME%.exe" "%APP_EXE_NAME%.exe" >nul
copy /y "%~dp0Release_Portable\version.json" "version.json" >nul

git add -A
git commit -m "Release %APP_EXE_NAME% (%BUILD_DATE%)"
if errorlevel 1 (
    echo [THONG BAO] Khong co thay doi moi so voi tren GitHub.
) else (
    git push origin main
    if errorlevel 1 (
        echo [LOI] Day file len GitHub that bai!
        popd
        rmdir /s /q "%GIT_TMP%" 2>nul
        pause
        exit /b 1
    )
    echo [THANH CONG] Da tu dong up %APP_EXE_NAME%.exe va version.json len GitHub!
)
popd
rmdir /s /q "%GIT_TMP%" 2>nul

echo ========================================================
echo  HOAN TAT TAT CA BUOC DONG GOI ^& CAP NHAT GITHUB!
echo   - Phien ban : v%CLEAN_VER% (%BUILD_DATE%)
echo   - Kho GitHub: %GITHUB_URL%
echo ========================================================
pause