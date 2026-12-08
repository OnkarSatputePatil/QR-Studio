# ZIP delivery and first run

1. Extract `QR-Studio.zip`.
2. Open a terminal in the extracted `QR-Studio` folder.
3. Create and activate a Python virtual environment.
4. Install `requirements.txt`.
5. Copy `.env.example` to `.env` and set a unique `SECRET_KEY`.
6. Run `python manage.py migrate`. Initial migrations are included.
7. Create an administrator with `python manage.py createsuperuser`.
8. Start with `python manage.py runserver 0.0.0.0:8000`.

The archive intentionally excludes the local SQLite database, media uploads, secrets and virtual environment.
