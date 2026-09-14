# Deferred actions

These steps come from `IMPROVEMENT_SPEC_2026-09-11.md` but were not done, because
each one deletes something, touches credentials, or changes another project.
Each entry says what the step is, why the spec wants it, what to check first, and
the exact commands.

Written 2026-09-13. Run the commands from `/home/john/fable5/ui-designs` unless
the entry says otherwise.

---

## 1. Delete the superseded wizard backend `agent-intake/backend/`

**What.** The JSON-file FastAPI service (`main.py`, `requirements.txt`, `tests/`,
plus the new `SUPERSEDED.md` pointer).

**Why.** Spec item 1: one backend. Its surface (`GET/POST /api/intakes`,
`GET /api/intakes/{id}`, `GET /api/health`, full-payload storage) is now in
`backend/`, its useful tests were carried over to
`backend/tests/test_intake_backend.py`, and `agent-intake/start_backend.sh` no
longer starts it.

**Check first.**
- No intakes are stored in it: `ls agent-intake/backend/data/ 2>/dev/null` shows
  nothing (it was empty on 2026-09-13). If `intakes.json` exists, import it through
  the new API before deleting, as in the snippet below.
- Nothing still starts it: `grep -rn "agent-intake/backend" --exclude-dir=node_modules --exclude-dir=.git .`
  should list only docs and this file.

```bash
# only if agent-intake/backend/data/intakes.json exists and backend/ is running:
python3 - <<'EOF'
import json, urllib.request
for rec in json.load(open("agent-intake/backend/data/intakes.json")):
    body = json.dumps({k: v for k, v in rec.items() if k not in ("id", "receivedAt")}).encode()
    req = urllib.request.Request("http://localhost:8500/api/intakes", data=body,
                                 headers={"Content-Type": "application/json"})
    try: print(urllib.request.urlopen(req).status, rec["id"])
    except Exception as e: print("rejected (gates?)", rec["id"], e)
EOF

git rm -r agent-intake/backend
rm -rf agent-intake/backend          # removes the untracked .venv / __pycache__ left behind
git commit -m "Remove the superseded JSON-file wizard backend"
```

---

## 2. Move `ai-backend/.env` to `backend/.env`, then delete `ai-backend/`

**What.** Your untracked AI provider config (`ai-backend/.env`, which may hold
`ANTHROPIC_API_KEY` or `OLLAMA_BASE_URL`), the old `.venv`, and the tracked
leftovers: `README.md` (now a pointer), `run.sh` (now prints a "merged" message
and exits 1), `requirements.txt`, and `tests/conftest.py`.

**Why.** Spec item 1: one backend. The AI code is `backend/ai/`, its routes are
`/api/ai/*` on port 8500, its tests are `backend/tests/test_ai.py`. The `.env` was
not moved because it is a credentials file. `backend/main.py` still reads
`ai-backend/.env` as a fallback so nothing broke.

**Check first.**
- `backend/.env` does not already exist (`ls -la backend/.env`). If it does, merge by hand.
- `.gitignore` ignores `.env` at any depth (it does: the root `.gitignore` has `.env`).
- Nothing outside this repo runs `ai-backend/run.sh` or points at port 8600
  (`agent-intake/design_reference/ChatAssistant.dc.html` does, but it is spec only).

```bash
[ -e backend/.env ] || mv ai-backend/.env backend/.env
git check-ignore backend/.env        # must print backend/.env
git rm -r ai-backend
rm -rf ai-backend                     # the untracked .venv / __pycache__
```

Then delete the fallback in `backend/main.py`, these two lines:

```python
    # Pre-merge location of the AI provider config; read if still present.
    load_dotenv(_here.parent / "ai-backend" / ".env")
```

```bash
python3 -m pytest && git commit -am "Remove the merged ai-backend leftovers"
```

---

## 3. Retire `/home/john/fable5/intake` to a pointer

**What.** Reduce the duplicate project to a README that points here.

**Why.** Spec item 2: exactly one runnable Agent Intake in the workspace, with
`ui-designs` canonical. Its `_source/` handoff has already been copied to
`agent-intake/_source/` (verified identical with `diff -rq`), and its start
scripts were byte-identical to `agent-intake/`'s.

**Check first. This one is a real decision, not a formality.**
- `intake` is not a stale copy any more. Another pass on 2026-09-11 added work
  there that this repo does not have: `backend/contracts.py` (server-side contract
  import validation), server drafts (`/api/drafts`, `/api/intakes/{id}/draft`),
  a frontend mirror of the gates with parity tests (`frontend/src/lib/gates.js`,
  `backend/tests/test_gate_parity.py`), and JS unit tests for `contractSchema`.
- `intake/DEFERRED_ACTIONS.md` recommends the opposite choice: making `intake`
  canonical. The two specs disagree. Settle that before running anything below.
- Decide what to port first. Server drafts feed `intake-drafts-persistence`, item 3
  in `ROADMAP.md`. The gate names here (`no_blockers`, `exec_signoff`,
  `contracts_defined`, `path_justified`) and the 422 shape
  (`{"detail": {"error": "gate_check_failed", "failures": [...]}}`) match
  `intake`'s, so the gate tests port directly. `intake` also has a step-1
  `ideation_complete` gate that this repo leaves out, because the wizard never
  gated step 1.
- `git -C /home/john/fable5/intake status` is clean and its history is pushed or
  archived somewhere.

```bash
cd /home/john/fable5
# 1. keep a restorable copy outside the workspace tree
tar -czf ~/intake-before-retire-$(date +%F).tar.gz --exclude=node_modules --exclude=.venv intake

# 2. reduce to a pointer (inside intake's own git history, so it is reversible)
cd intake
git rm -r -q backend frontend start_all.sh start_backend.sh start_frontend.sh stop_all.sh pytest.ini
cat > README.md <<'EOF'
# Agent Intake: moved

The canonical Agent Intake is `/home/john/fable5/ui-designs` (React frontend in
`agent-intake/frontend/`, backend in `backend/`). This directory is kept only
for its git history and `_source/` handoff, which is also in
`ui-designs/agent-intake/_source/`. Do not add features here.
EOF
git add README.md && git commit -m "Retire: Agent Intake now lives in ui-designs"
rm -rf backend frontend logs        # untracked .venv, node_modules, data, logs
```

---

## 4. Record the canonical-copy decision outside this repo

**What.** Two notes in places this pass was not allowed to edit:

- `/home/john/fable5/intake/README.md`: covered by the pointer README in item 3.
  If you keep `intake` alive for a while, add this line at the top instead:
  `> Canonical copy: /home/john/fable5/ui-designs. Do not add features here.`
- The workspace `CLAUDE.md`: `/home/john/fable5/CLAUDE.md` does not exist.
  The closest file is `/home/john/fable5/AGENTS.md`, a session handoff note.

**Why.** Spec item 2: "Record the decision in both READMEs and in the workspace
`CLAUDE.md`". This repo's `README.md`, `agent-intake/README.md` and `CLAUDE.md`
already carry it.

**Check first.** Whether you want a workspace-level `CLAUDE.md` at all. Claude
Code loads it for every project under `/home/john/fable5`.

```bash
cat >> /home/john/fable5/CLAUDE.md <<'EOF'

## Agent Intake
The canonical Agent Intake app is `ui-designs/` (frontend `ui-designs/agent-intake/frontend`,
backend `ui-designs/backend`). `intake/` is a retired duplicate; do not add features there.
EOF
```
