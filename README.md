# restaurant_pos

A simple Restaurant Point of Sale (POS) built with Django. Single-port app (Django serves pages and APIs). Tailwind via CDN.

## Quick Setup

**Windows:**
```powershell
.\setup.bat
.\runserver.bat
```

**macOS/Linux:**
```bash
./setup.sh
./runserver.sh
```

**Manual Setup:**

Windows (PowerShell):
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data  # optional: create sample tables and menu
python manage.py createsuperuser  # optional
python manage.py runserver
```

macOS/Linux:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data  # optional: create sample tables and menu
python manage.py createsuperuser  # optional
python manage.py runserver
```

Visit `http://127.0.0.1:8000/`.

## Pages
- `/` Floor plan
- `/tables/<id>/order/` Create order
- `/orders/<id>/` View order
- `/orders/<id>/bill/` Billing & payment
- `/dashboard/` Active orders

## APIs
- `GET /api/tables/`
- `POST /api/tables/<id>/occupy/`
- `GET /api/menu/`
- `POST /api/orders/`
- `PUT /api/orders/<id>/add-items/`
- `GET /api/orders/<id>/`
- `POST /api/orders/<id>/complete/`
- `POST /api/payments/`

## Notes
- 5% tax; Decimal math; table status auto-updated; availability validated.
