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
