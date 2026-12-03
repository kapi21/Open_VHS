@echo off
REM ST VHS — abre solo la GUI (sin pantalla negra de CMD)
cd /d "%~dp0"
wscript //nologo "%~dp0VHS_Converter.vbs"
exit /b 0
