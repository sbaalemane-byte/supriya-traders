# Supriya Traders

A Flask application for the Supriya Traders construction materials business in Shivamogga.

## Features

- Responsive public website and product catalogue
- Search and category/brand product filters
- General, product, delivery, bulk, RMC, paint and waterproofing enquiries
- SQLite database with Flask-SQLAlchemy
- Secure Flask-Login administration
- CSRF protection and server-side form validation
- Product image uploads with restricted image formats
- WhatsApp, Google Maps, sitemap and LocalBusiness metadata hooks

## Local setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

Set `SECRET_KEY`, `ADMIN_USERNAME`, `ADMIN_PASSWORD` and business contact values in `.env` before starting. The development server opens at `http://127.0.0.1:5000`.

The configured admin is created during first database initialization.

## Tests

```powershell
pytest -q
```

## Production

- Set a strong, random `SECRET_KEY`
- Use a persistent database and set `DATABASE_URL`
- Configure HTTPS and secure cookies
- Use a production WSGI server behind a reverse proxy
- Configure persistent storage for uploaded product images
- Set real phone, WhatsApp, email and Google Maps values
- Create regular database and media backups

Do not publish brand authorization or exact prices unless they have been confirmed.
