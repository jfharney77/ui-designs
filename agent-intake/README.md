# Agent Intake

A five-checkpoint, human-in-the-loop wizard that takes an AI-agent proposal from
raw idea to a committed delivery path, in the Dell Technologies Support look-and-feel.

This directory holds both the **working application** and the original **design
references** it was built from.

- **Frontend** — React + Vite (`frontend/`)
- **Backend** — Python + FastAPI (`backend/`)
- **Design references** — the original `.dc.html` prototypes, portable JS, Dell site
  screenshots, and the `new-widget.py` scaffold (`design_reference/`). These are the
  spec the app was recreated from; they are not part of the running app.

## The five gated steps

1. **Ideate** — capture the raw idea (problem, opportunity, why an agent).
2. **Assess & Align** — stakeholder roster + readiness summary; blockers gate progress.
3. **Exec Sign-off** — recorded approval decisions; needs ≥1 approval, 0 rejections.
4. **Spec Design** — define one or more agent contracts (name, description, latency, UCR); manual, JSON, or CSV entry.
5. **Path Decision** — review the full record, score delivery paths, pick one with a justification, submit.

On submit the wizard emits an `intake:submitted` event and POSTs the payload to
`http://localhost:8500/api/intakes`.

## Run

```bash
./start_all.sh      # starts backend (8500) + frontend (5173)
./stop_all.sh       # stops both
```

Or individually: `./start_backend.sh`, `./start_frontend.sh`.

First run creates a Python virtualenv (`backend/.venv`) and installs npm deps.
Then open http://localhost:5173.

## API

| Method | Path                  | Purpose                    |
|--------|-----------------------|----------------------------|
| GET    | `/api/health`         | Health check               |
| GET    | `/api/intakes`        | List submitted intakes     |
| GET    | `/api/intakes/{id}`   | Fetch one intake           |
| POST   | `/api/intakes`        | Submit an intake           |

Submitted intakes persist to `backend/data/intakes.json`. Interactive docs at
http://localhost:8500/docs.

## Notes

- `frontend/src/lib/contractSchema.js` is the portable versioned validation/migration
  logic from the handoff (ported to an ES module), shared by the JSON/CSV import.
- Draft state is auto-saved to `localStorage` (`agent-intake:draft:v1`) and restored on load.
- `delllogo.png` is Dell's wordmark — replace with your own licensed asset before shipping.
- The `design_reference/` prototypes run only in the design preview runtime
  (`support.js`); they are kept as the source-of-truth spec, not shipped in the app.
