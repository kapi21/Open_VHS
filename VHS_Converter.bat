@echo off
REM ========================================
REM VHS España 80s Converter - Launcher
REM ========================================

title VHS España 80s Converter

REM Cambiar al directorio del script
cd /d "%~dp0"

echo.
echo ========================================
echo  VHS ESPAÑA 80s CONVERTER
echo  Optimizado para Sony Trinitron 4:3
echo ========================================
echo.
echo Iniciando aplicacion...
echo.

REM Ejecutar la aplicación Python
python vhs_converter.py

REM Si hay error, pausar para ver el mensaje
if errorlevel 1 (
    echo.
    echo ========================================
    echo ERROR: No se pudo iniciar la aplicacion
    echo ========================================
    echo.
    echo Posibles causas:
    echo - Python no esta instalado
    echo - No se instalaron las dependencias (pip install -r requirements.txt)
    echo.
    pause
)
