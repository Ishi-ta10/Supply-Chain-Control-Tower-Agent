# AI Powered Supply Chain Control Tower

This project is a local proof of concept with a React/Vite dashboard and a FastAPI backend. The backend reads the Excel workbooks in the repository root and exposes shipment analytics plus an AI investigation workflow.

## Project structure

- `supply-chain-control-tower/backend` - FastAPI API and investigation agents
- `supply-chain-control-tower/frontend` - React/Vite dashboard
- `*.xlsx` - demo supply-chain data files

## Requirements

- Python 3.10+
- Node.js 18+
- An OpenAI-compatible API key for the investigation workflow

## Run the backend

From PowerShell:

```powershell
cd supply-chain-control-tower/backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and set OPENAI_API_KEY
uvicorn app.main:app --reload --port 8000
```

The backend loads the Excel files from the repository root by default. To use another directory, set `SUPPLY_CHAIN_DATA_DIR` in `.env` to an absolute path.

## Run the frontend

In a second terminal:

```powershell
cd supply-chain-control-tower/frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal, normally `http://localhost:5173`.

## Main API routes

- `GET /` - health check
- `GET /api/v1/kpis` - KPI values
- `GET /api/v1/issues` - delayed shipment issues
- `GET /api/v1/charts/trend` - shipment trend data
- `GET /api/v1/charts/status` - shipment status data
- `POST /api/v1/investigate` - shipment investigation

## GitHub publishing

After creating an empty repository under the intended GitHub account:

```powershell
git init
git branch -M main
git add .
git commit -m "Initial supply chain control tower"
git remote add origin https://github.com/<github-user>/<repository>.git
git push -u origin main
```

Do not commit `backend/.env`; it is intentionally ignored. Use `backend/.env.example` as the template.
