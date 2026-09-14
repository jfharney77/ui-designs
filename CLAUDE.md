# ui-designs — project notes

Canonical home of the **Agent Intake** app (a 5-step human-in-the-loop wizard:
Ideate → Assess & Align → Exec Sign-off → Spec Design → Path Decision).
`/home/john/fable5/intake` is an older duplicate; do not add features there.

- Frontend: `agent-intake/frontend/` (React + Vite, port 5173)
- Backend: `backend/` (FastAPI + SQLite, port 8500), including the AI routes
  under `/api/ai/*`. It is the only backend; `agent-intake/backend/` and
  `ai-backend/` are superseded leftovers (see `DEFERRED_ACTIONS.md`).
- Spec: `agent-intake/design_reference/` (`.dc.html` prototypes, mirrored in
  Claude Design project `7225a50c-126e-4384-aee1-eedc6952c082`) and
  `agent-intake/_source/` (the original handoff)
- Gates: decided only by `backend/gates.py`; the wizard asks
  `POST /api/intakes/check` before advancing. Never re-implement a gate in React.

## Styling

The Dell Support conventions are mechanical now:

- Tokens: `agent-intake/frontend/src/tokens.css` (colors, font stack, radii,
  gap scale). No raw colors anywhere else.
- Lint: `npm run lint:design` in `agent-intake/frontend` (rules in
  `scripts/lint-design.mjs`, each with its reason). CI runs it.

Two gotchas the lint cannot explain on its own:

- Page-level button classes are `wzBtn*` because child helmet styles in the
  Claude Design runtime clobber generic names like `.btn`. The lint bans `.btn`;
  this is why.
- `.dc.html` files need `./support.js`, and `dc-import` children only load over
  HTTP, not `file://`: `cd agent-intake/design_reference && python3 -m http.server 8000`.

## Next

`ROADMAP.md` lists the five `next` recommendations in dependency order. Each file
in `recommendations/` has a status, its dependencies, and what is built so far.
Verify end-to-end behavior against the spec text before marking one `shipped`.

## Run and test

`agent-intake/start_all.sh` (backend + frontend), `agent-intake/stop_all.sh`.
`python3 -m pytest` from the repo root runs the backend suite offline.
