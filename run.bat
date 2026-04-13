@echo off
title EduReserve - Online Course Reservation System
echo.
echo  ============================================
echo    EduReserve - Course Reservation System
echo  ============================================
echo.
echo  Starting application...
echo.

python main.py

if %errorlevel% neq 0 (
    echo.
    echo  ERROR: Could not start the application.
    echo  Make sure Python 3.8+ is installed and tkinter is available.
    echo  Download Python from: https://www.python.org/downloads/
    echo.
    pause
)
