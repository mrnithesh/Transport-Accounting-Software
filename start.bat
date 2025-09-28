@echo off
echo Starting Transport Accounting System...
echo.
echo Activating virtual environment...
call .venv\Scripts\activate

echo.
echo Starting application...
echo Default login: admin / admin
echo Access at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the application
echo.

python run.py

pause
