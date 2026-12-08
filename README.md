# QR Studio

QR Studio is a Django-based QR code workspace for generating, customizing, saving and exporting QR codes, with dynamic redirect links and scan reporting.

## Features

- Django registration, login, logout and per-user data isolation.
- QR payload builders for URL, text, email, phone, SMS, Wi-Fi, vCard, location and calendar events.
- PNG and SVG generation, PDF export, ZIP export, color/size/quiet-zone/error-correction settings.
- QR history, title search, type filter, favorites and deletion.
- Dynamic redirect codes, active/expiry checks, optional password hashes and scan events.
- Bulk CSV processing for URL, text and phone values, with per-row error reporting.
- Responsive dark/light interface with persistent theme selection.
- Django automated tests.

## Stack

Python 3, Django, SQLite, Django ORM, Django templates, custom CSS, vanilla JavaScript, qrcode, Pillow, ReportLab and python-dotenv.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux/Termux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/.

## Termux (Android)

```bash
pkg update && pkg upgrade
pkg install python
cd ~/storage/shared
unzip QR-Studio.zip
cd QR-Studio
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```
Open `http://127.0.0.1:8000/` in the Android browser. Keep Termux running while using the site. On Termux, install Pillow build prerequisites only if pip reports a wheel/build issue; use the current Termux package manager instructions for your device.

## Windows

Install Python 3.11 or newer from python.org and enable the PATH option. In PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
py manage.py migrate
py manage.py createsuperuser
py manage.py runserver
```

## Linux

Install Python 3, venv and pip using your distribution package manager, then:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Dynamic QR deployment note

Dynamic QR images contain `BASE_URL/qr/r/<code>/`. Set `BASE_URL` to the publicly reachable HTTPS domain before creating production QR codes. A localhost URL works only on the same device/network context and is not a public redirect destination. Static QR scans are not measurable by this server. Deploy behind HTTPS, set `DEBUG=False`, configure `ALLOWED_HOSTS`, use a strong `SECRET_KEY`, and configure secure cookies/proxy settings before production.

## CSV format

```csv
type,title,value
url,Company website,https://example.com
text,Welcome message,Hello there
phone,Support phone,+911234567890
```
Maximum upload is 2 MB and the app processes up to 300 rows per request.

## Tests

```bash
python manage.py test tests
```
Tests cover payloads, image formats, authentication restrictions, ownership isolation and dynamic scan recording. Additional production QA should include mobile browser testing, decoded QR testing on physical devices, deployment security review, and load testing.

## Known limitations

- The generator form currently exposes one general content field; advanced structured fields are supported by the payload service but are not yet presented as dedicated per-type form controls.
- The dashboard charts are intentionally lightweight; analytics are based only on recorded dynamic redirects.
- The optional logo overlay service is implemented as a service hook but the upload UI is not included in this initial release.
- Pattern styles, gradients, QR edit/rename UI, expiration/password management UI, rate limiting, and richer activity feeds are not included yet.
- Bulk output is a ZIP and does not persist generated rows as library records.
- SVG output supports color but not raster logo overlays.

## Project structure

`config/` settings and routing · `accounts/` authentication · `dashboard/` overview · `qr_codes/` models, QR services, management and exports · `analytics/` scan events and reports · `bulk_generator/` CSV workflow · `templates/` Django templates · `static/` custom CSS/JS · `tests/` automated tests.

## GitHub

Create an empty GitHub repository, then from this folder run:

```bash
git init
git add .
git commit -m "Initial QR Studio release"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/QR-Studio.git
git push -u origin main
```
Never commit `.env`, `db.sqlite3`, `media/` or your virtual environment.
