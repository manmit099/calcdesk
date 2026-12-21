# Calc-Desk Web V2.3

Calc-Desk is a calculator-first web application. Python is the primary calculation language; FastAPI exposes the calculation services. The browser uses HTML, CSS and a small amount of JavaScript for interaction and API requests.

## Included tools

- Scientific calculator: arithmetic, powers, modulo, constants, trigonometric and inverse-trigonometric functions, square root, logarithms, exponential, factorial and absolute value. Supports DEG/RAD modes.
- Financial calculators: EMI, SIP, compound interest and GST.
- Currency converter: live public exchange rates with a secondary provider and a bundled fallback snapshot for the listed showcase currencies.
- Time-zone converter: Python `zoneinfo` conversion using IANA zones, including daylight-saving validation. Nonexistent local times are rejected; repeated times use the earlier occurrence and disclose that choice.

## Run on Windows

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000`. API docs: `http://127.0.0.1:8000/docs`.

## Test

```powershell
py -m pytest -q
```

## Deploy to Vercel

1. Push the project files to the GitHub repository.
2. Import the repository in Vercel.
3. Set Framework Preset to **Other** and Root Directory to the repository root.
4. Do not set a custom build command or output directory. Vercel uses `vercel.json` and the root `requirements.txt`.
5. Redeploy after pushing the changes.

`vercel.json` explicitly builds the FastAPI entry point at `api/index.py` and routes incoming paths to that ASGI application. The application serves both `/api/...` endpoints and the files in `frontend/`.

## API routes

| Method | Route | Purpose |
|---|---|---|
| POST | `/api/scientific/calculate` | Scientific expression evaluation |
| POST | `/api/financial/calculate` | EMI, SIP, compound interest and GST |
| GET | `/api/currency/convert` | Currency conversion |
| GET | `/api/timezone/convert` | IANA time-zone conversion |
| GET | `/api/health` | Backend health check |

## Notes

- Currency conversion requires network access for live rates. If both providers are unavailable, the converter uses the bundled snapshot, which can be outdated; the UI shows its snapshot date.
- Time-zone conversion uses the IANA database supplied by the `tzdata` package, including on Windows and serverless deployments.
- Financial calculations are estimates. SIP assumes contributions at the beginning of each month.
- No user account or persistent calculation history is implemented in this version.
