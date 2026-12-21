# Calc-Desk frontend

The frontend is intentionally built with plain HTML, CSS and vanilla JavaScript. It is served by FastAPI from the `frontend/` directory.

## Design

- Dark scientific-calculator instrument styling.
- Scientific calculator is the initial screen.
- LCD-inspired scientific display and tactile keypad.
- Shared dark calculator visual language across financial, currency and timezone tools.
- Responsive layout and keyboard Enter support for scientific calculations.

## Integration

The frontend calls the Python API using same-origin `/api/...` routes. No separate frontend dev server is required. Start FastAPI from the project root:

```powershell
py -m uvicorn backend.main:app --reload
```

Then open `http://127.0.0.1:8000`.
