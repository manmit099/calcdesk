# Calc-Desk backend

The backend is Python-first and uses FastAPI. Business logic lives in `backend/services`, HTTP endpoints in `backend/routers`, request validation in `backend/schemas`, and automated tests in `backend/tests`.

## Modules

- `services/scientific.py`: restricted AST-based scientific expression evaluator. It does not call Python `eval`.
- `services/financial.py`: EMI, SIP, compound interest and GST formulas with numeric range validation.
- `services/currency.py`: no-key public exchange-rate client with a 15-minute in-memory cache and bundled demo-rate fallback.
- `services/datetime_tools.py`: IANA timezone conversion.
- `routers/`: HTTP request/response boundary and validation errors.
- `main.py`: application setup, router registration, health endpoint and static frontend hosting.

## Run and test

```powershell
py -m pip install -r backend/requirements.txt
py -m uvicorn backend.main:app --reload
py -m pytest -q
```

Interactive API documentation is at `/docs`.
