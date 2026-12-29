@echo off
chcp 65001 >nul
cd /d "%~dp0"
"D:\miniconda3\envs\rembg\python.exe" idphoto.py samples --color all --size 1 --sheet
pause