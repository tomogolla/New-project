# BI Implementation Specialist Website

This project starts your profile website as a small Flask backend with a Svelte frontend.

## Structure

- `backend/app.py` serves the API and can serve a built frontend
- `backend/content.py` holds the profile and service content as structured data
- `frontend/` contains the Svelte app

## Run the backend

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python backend/app.py
```

The Flask API will be available at `http://127.0.0.1:5000/api/profile`.

## Contact form email

The contact form posts to `POST /api/contact` and sends inquiries to
`tomogolla637@gmail.com`. Configure SMTP credentials before using it in
production. You can either set environment variables directly or add them to
a local `.env` file in the project root:

```powershell
$env:SMTP_HOST="smtp.gmail.com"
$env:SMTP_PORT="587"
$env:SMTP_USERNAME="your-sending-email@gmail.com"
$env:SMTP_PASSWORD="your-app-password"
$env:SMTP_FROM="your-sending-email@gmail.com"
```

You can override the recipient with `CONTACT_EMAIL_TO`.

## Newsletter subscriptions

The newsletter form posts to `POST /api/newsletter` and stores subscribers in
MySQL. Create a database and app user first:

```sql
CREATE DATABASE portfolio_site CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'portfolio_user'@'localhost' IDENTIFIED BY 'your-password';
GRANT ALL PRIVILEGES ON portfolio_site.* TO 'portfolio_user'@'localhost';
FLUSH PRIVILEGES;
```

Then configure the Flask environment before starting the backend:

```powershell
$env:MYSQL_HOST="127.0.0.1"
$env:MYSQL_PORT="3306"
$env:MYSQL_DATABASE="portfolio_site"
$env:MYSQL_USER="portfolio_user"
$env:MYSQL_PASSWORD="your-password"
```

The app automatically creates the `newsletter_subscribers` table on first
signup. The table definition is also available in `backend/schema.sql` if you
prefer to run it manually. You can override the table name with
`MYSQL_NEWSLETTER_TABLE`.

## Run the frontend

```powershell
cd frontend
npm install
npm run dev
```

The Svelte app will run on `http://127.0.0.1:5173` and proxy `/api` calls to Flask.

## Production build

```powershell
cd frontend
npm run build
```

After that, Flask can serve the compiled frontend from `frontend/dist`.
