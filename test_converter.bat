@echo off
REM Script de prueba rápida del VHS Converter
echo ========================================
echo VHS España 80s Converter - Test Script
echo ========================================
echo.
echo Procesando 1x01.mkv con intro vintage...
echo.

python vhs_converter.py --test "1x01.mkv"

echo.
echo ========================================
echo Test completado. Revisa el archivo de salida.
echo ========================================
pause
