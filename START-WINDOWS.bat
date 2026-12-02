@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -c "import sys,tkinter; assert sys.version_info >= (3,11)" >nul 2>nul
if errorlevel 1 goto python
py -3 Packsmith.py
if errorlevel 1 pause
exit /b
:python
python -c "import sys,tkinter; assert sys.version_info >= (3,11)" >nul 2>nul
if errorlevel 1 goto missing
python Packsmith.py
if errorlevel 1 pause
exit /b
:missing
echo Packsmith benoetigt Python 3.11 oder neuer mit Tcl/Tk.
echo https://www.python.org/downloads/windows/
pause
exit /b 1
