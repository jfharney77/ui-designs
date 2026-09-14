# Agent Intake

A five-checkpoint, human-in-the-loop wizard that takes an AI-agent proposal from
raw idea to a committed delivery path, in the Dell Technologies Support look-and-feel.

This is the canonical copy of the app. `/home/john/fable5/intake` duplicates it
and is due to become a pointer here (see `../DEFERRED_ACTIONS.md`).

This directory holds both the **working application** and the original **design
references** it was built from.

- **Frontend** — React + Vite (`frontend/`)
- **Backend** — Python + FastAPI + SQLite, the repo-root `../backend/` (port 8500).
  The JSON-file service in `agent-intake/backend/` is superseded and unused.
- **Design references** — the original `.dc.html` prototypes, portable JS, Dell site
  screenshots, and the `new-widget.py` scaffold (`design_reference/`). These are the
  spec the app was recreated from; they are not part of the running app.
- **Original handoff** — `_source/`: `agent-intake.pptx`, `Agent Intake Process.zip`, and
  its unpacked contents, carried over from `/home/john/fable5/intake`.

## The five gated steps

1. **Ideate** — capture the raw idea (problem, opportunity, why an agent).
2. **Assess & Align** — stakeholder roster + readiness summary; blockers gate progress.
3. **Exec Sign-off** — recorded approval decisions; needs ≥1 approval, 0 rejections.
4. **Spec Design** — define one or more agent contracts (name, description, latency, UCR); manual, JSON, or CSV entry.
5. **Path Decision** — review the full record, score delivery paths, pick one with a justification, submit.

The gates are decided by the backend (`../backend/gates.py`), not by React state.
Continue calls `POST /api/intakes/check?step=N` and advances only when the server
says the step passes; the error shown is the server's message. Submit POSTs to
`/api/intakes`, which enforces every gate again; a rejection sends you back to the
earliest failing step. The `intake:submitted` event fires only after the server
accepts the record. With the backend down, the wizard cannot advance (your draft
is still saved in the browser).

## Run

```bash
./start_all.sh      # starts backend (8500) + frontend (5173)
./stop_all.sh       # stops both
```

Or individually: `./start_backend.sh`, `./start_frontend.sh`.

First run creates a Python virtualenv (`../backend/.venv`) and installs npm deps.
Then open http://localhost:5173.

## API

The full endpoint table is in [`../backend/README.md`](../backend/README.md).
The wizard uses `POST /api/intakes`. Interactive docs at http://localhost:8500/docs.

## Notes

- `frontend/src/lib/contractSchema.js` is the portable versioned validation/migration
  logic from the handoff (ported to an ES module), shared by the JSON/CSV import.
- Draft state is auto-saved to `localStorage` (`agent-intake:draft:v1`) and restored on load.
- `delllogo.png` is Dell's wordmark — replace with your own licensed asset before shipping.
- The `design_reference/` prototypes run only in the design preview runtime
  (`support.js`); they are kept as the source-of-truth spec, not shipped in the app.
