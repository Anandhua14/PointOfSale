@echo off
echo Creating virtual environment...
python -m venv venv
echo.
echo Virtual environment created. Activating...
call venv\Scripts\activate.bat
echo.
echo Installing dependencies...
pip install -r requirements.txt
echo.
echo Creating database...
python manage.py migrate
echo.
echo Setup complete!
echo.
echo To run the server, execute: runserver.bat
echo Or manually: venv\Scripts\activate && python manage.py runserver
pause

