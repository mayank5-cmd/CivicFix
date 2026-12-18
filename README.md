# CivicFix — Meerut Community Issue Reporting

A responsive Flask + MySQL CRUD application with Citizen and Admin roles.

## Features in this starter
- Citizen registration and login
- Password hashing
- Create, read, edit and delete complaints
- Citizens can edit/delete only their own Pending complaints
- Admin dashboard, search and status filters
- Admin status updates with a status-history audit trail
- Optional complaint image upload (PNG/JPG/JPEG/WEBP, max 5 MB)
- Responsive Bootstrap interface

## 1. Requirements
- Python 3.10+
- MySQL Server 8+
- MySQL Workbench or MySQL command-line client

## 2. Create the database
Run `schema.sql` in MySQL Workbench, or:

```bash
mysql -u root -p < schema.sql
```

## 3. Configure environment
Create a virtual environment:

```bash
python -m venv venv
```

Activate it:

Windows:
```powershell
venv\Scripts\activate
```

Linux/macOS:
```bash
source venv/bin/activate
```

Install packages:
```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then set your MySQL password and a strong `SECRET_KEY`.

Windows PowerShell:
```powershell
Copy-Item .env.example .env
```

Linux/macOS:
```bash
cp .env.example .env
```

Load `.env` by adding `from dotenv import load_dotenv; load_dotenv()` immediately after imports in `app.py`, or set the environment variables in your terminal. (The starter intentionally does not silently load environment files.)

## 4. Create the first admin
Register a normal account through the website, then promote it in MySQL:

```sql
USE civicfix;
UPDATE users SET role='admin' WHERE email='your-email@example.com';
```

Do not expose public admin registration.

## 5. Run
```bash
python app.py
```
Open http://127.0.0.1:5000

## Project structure
```text
civicfix/
├── app.py
├── schema.sql
├── requirements.txt
├── .env.example
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── admin.html
│   ├── complaint_form.html
│   ├── complaint_detail.html
│   └── error.html
└── static/
    ├── css/style.css
    └── uploads/
```

## Important production work still needed
This is a local development foundation, not yet production-hardened. Before public deployment add CSRF protection (Flask-WTF), rate limiting, secure cookie settings, image content/MIME validation and randomized filenames, logging, database migrations, backups, HTTPS, and a production WSGI server. Add pagination before handling large complaint volumes.
