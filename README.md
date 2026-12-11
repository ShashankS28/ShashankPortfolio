# Shashank S — Portfolio

A responsive React portfolio with a FastAPI backend. The API serves profile and project data; the contact form stores submissions in SQLite and can email them to the portfolio owner through SMTP.

## Run locally

Requirements: Node.js 20+ and Python 3.10+.

### Start the backend

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
```

Before starting the API, set the SMTP variables documented below if you want form submissions delivered by email. For Gmail, use an App Password rather than your normal account password.

### Start the frontend

In a second terminal:

```powershell
npm install
npm run dev
```

Open the **Local** address printed by Vite, usually `http://localhost:5173`. The API docs are at `http://localhost:8000/docs`.

## Publish online

The repository contains `netlify.toml` for the React site. Netlify hosts the frontend; deploy the FastAPI backend separately as a Render web service.

### 1. Push the project to GitHub

Create an empty GitHub repository, then from this folder run:

```powershell
git init
git add .
git commit -m "Initial portfolio"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Replace the remote URL with the repository URL GitHub gives you. `.gitignore` excludes local database files, virtual environments, and environment secrets.

### 2. Deploy the API on Render

Create a **Web Service** from that GitHub repository. Leave the Root Directory blank, then use:

- Build command: `pip install -r backend/requirements.txt`
- Start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`

Set `PORTFOLIO_CORS_ORIGINS` to your Netlify site origin, for example `https://your-site.netlify.app` (no trailing slash). For contact email, also set `PORTFOLIO_SMTP_HOST`, `PORTFOLIO_SMTP_PORT`, `PORTFOLIO_SMTP_USERNAME`, `PORTFOLIO_SMTP_PASSWORD`, `PORTFOLIO_FROM_EMAIL`, and `PORTFOLIO_TO_EMAIL` as service environment variables. Never commit real credentials.

For persistent SQLite storage on Render, attach a persistent disk mounted at `/var/data` and set `PORTFOLIO_DB_PATH=/var/data/portfolio.db`. Without persistent storage, locally saved messages may not survive service replacement or redeployment.

### 3. Deploy the frontend on Netlify

Import the same GitHub repository into Netlify. The included config uses `npm run build` and publishes `frontend/dist`. After the API is live, add this Netlify environment variable and trigger a new deploy:

- `VITE_API_BASE_URL` = your Render service URL, such as `https://your-api.onrender.com` (no trailing slash)

The site will use that URL for its profile, projects, and contact form. Push future changes to GitHub to trigger redeployment.

### Local email setup

Before running the backend in PowerShell, set your SMTP configuration in that terminal:

```powershell
$env:PORTFOLIO_SMTP_HOST = "smtp.gmail.com"
$env:PORTFOLIO_SMTP_PORT = "587"
$env:PORTFOLIO_SMTP_USERNAME = "your-sending-account@gmail.com"
$env:PORTFOLIO_SMTP_PASSWORD = "your-mail-provider-app-password"
$env:PORTFOLIO_FROM_EMAIL = "your-sending-account@gmail.com"
$env:PORTFOLIO_TO_EMAIL = "sshashank2028@gmail.com"
```
