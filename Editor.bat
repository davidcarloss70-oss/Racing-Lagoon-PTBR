@echo off
cd /d "%~dp0"
python Ferramentas\editor.py
if errorlevel 1 pause
