# Noble Star Chinese Language Academy

A beginner-friendly Flask website starter with:
- Home page
- HSK courses and tuition
- Class schedule
- Teacher profiles
- Online enrollment form
- Admin dashboard for editing course fees/schedules, adding/removing teachers, and reviewing enrollment requests
- Burmese / Chinese / English interface labels (starter translations)

## Run on Windows (PowerShell)

1. Open this folder in VS Code.
2. Open Terminal > New Terminal.
3. Create a virtual environment:

   `py -m venv .venv`

4. Activate it:

   `.\.venv\Scripts\Activate.ps1`

   If PowerShell blocks activation, run:

   `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

   Then activate again.

5. Install Flask:

   `py -m pip install -r requirements.txt`

6. Start the website:

   `py app.py`

7. Open `http://127.0.0.1:5000` in your browser.

## Admin login

Open `http://127.0.0.1:5000/admin/login`

Default starter login:
- Username: `admin`
- Password: `noble123`

IMPORTANT:
- Change the default password and SECRET_KEY before putting the site online.
- This starter is for development and learning. Before real public use, add CSRF protection, stronger authentication/password hashing, backups, privacy notice, and production hosting configuration.
- Teacher portraits are sample remote image URLs. Replace them with approved real teacher photos.
- Tuition fees are editable sample prices, not confirmed academy prices.
