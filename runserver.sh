#!/bin/bash
echo "Activating virtual environment..."
source venv/bin/activate
echo ""
echo "Starting Django development server..."
python manage.py runserver

