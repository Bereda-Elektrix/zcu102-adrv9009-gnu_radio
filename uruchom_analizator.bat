@echo off
title ADRV9009 - Analizator RX1 RX2

set "VSCODE=C:\Users\a.bereda2\AppData\Local\Programs\Microsoft VS Code\Code.exe"
set "NOTEBOOK=C:\Users\a.bereda2\Desktop\adi_python\01_ADRV9009_analizator_RX1_RX2_python.ipynb"

if not exist "%VSCODE%" (
    echo.
    echo BLAD: Nie znaleziono Visual Studio Code:
    echo "%VSCODE%"
    echo.
    pause
    exit /b 1
)

if not exist "%NOTEBOOK%" (
    echo.
    echo BLAD: Nie znaleziono notebooka:
    echo "%NOTEBOOK%"
    echo.
    pause
    exit /b 1
)

echo.
echo Uruchamianie notebooka w Visual Studio Code...
echo "%NOTEBOOK%"

start "" "%VSCODE%" --new-window "%NOTEBOOK%"

exit /b 0