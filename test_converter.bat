@echo off
REM Script de prueba CLI del VHS Converter
REM Uso: test_converter.bat [archivo.mkv]
REM Si no pasas archivo, usa 1x01.mkv en esta carpeta.

title VHS Converter - Test CLI
cd /d "%~dp0"

set "INPUT=%~1"
if "%INPUT%"=="" set "INPUT=1x01.mkv"

echo ========================================
echo VHS Espana 80s Converter - Test CLI
echo ========================================
echo.
echo Entrada: %INPUT%
echo.

if not exist "%INPUT%" (
    echo ERROR: No se encuentra "%INPUT%"
    echo Coloca un video de prueba o pasa la ruta:
    echo   test_converter.bat "C:\ruta\video.mkv"
    echo.
    pause
    exit /b 1
)

python vhs_converter.py --test "%INPUT%"
set "ERR=%ERRORLEVEL%"

echo.
echo ========================================
if "%ERR%"=="0" (
    echo Test completado OK. Revisa *_VHS.mp4
) else (
    echo Test FALLIDO. Codigo %ERR%
)
echo ========================================
pause
exit /b %ERR%
