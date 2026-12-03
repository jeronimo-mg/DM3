@echo off
setlocal

echo [1/3] Building frontend...
pushd frontend
call npm ci
if errorlevel 1 exit /b 1
call npm run build
if errorlevel 1 exit /b 1
popd

echo [2/3] Installing Python dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 exit /b 1

echo [3/3] Packaging DM3.exe with PyInstaller...
pyinstaller --noconfirm DM3.spec
if errorlevel 1 exit /b 1

echo.
echo Build concluido! Executavel gerado em: dist\DM3.exe
endlocal
