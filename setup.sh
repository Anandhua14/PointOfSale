#!/bin/bash
echo "Creating virtual environment..."
python3 -m venv venv
echo ""
echo "Virtual environment created. Activating..."
source venv/bin/activate
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
echo ""
echo "Creating database..."
python manage.py migrate
echo ""
echo "Setup complete!"
echo ""
echo "To run the server, execute: ./runserver.sh"
echo "Or manually: source venv/bin/activate && python manage.py runserver"

