@echo off
chcp 65001 >nul
echo ================================
echo      Password Generator Build
echo ================================
echo.
echo [1/2] Installing dependencies...
pip install pyinstaller customtkinter -q
echo [2/2] Building exe...
pyinstaller --noconfirm --onefile --windowed --name "PasswordGenerator" password_generator.py
echo.
echo ================================
echo Done\! File: dist\PasswordGenerator.exe
echo ================================
pause
