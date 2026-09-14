# Improvement Spec — ui-designs
**Date:** 2026-09-11

Design/prototype repo for Agent Intake (Ideate → Assess & Align → Exec Sign-off → Spec Design →
Path Decision) in the Dell Support look. Mid-rebuild: original Claude Design `.dc.html`
prototypes being recreated as React + Vite, with the backend surface in two generations
(`backend/` on 8500, `ai-backend/` on 8600). `recommendations/` holds 40 feature specs, one idea
each, with a first fan-out implementation already spread across the tree.

## 1. Finish the rebuild, and say where it stands

**Problem.** The README says "the repo is mid-rebuild" and the backend "exists in two
generations." Two backends and two frontend generations means four possible combinations, and
nothing states which one runs. Every change lands in an ambiguous place, and the 40
recommendations were fanned out across a codebase in this state.

**Do.**
- Declare the target: React frontend + one backend. Name which of `backend/` and `ai-backend/`
  survives, and what the other one's surviving endpoints are being merged into.
- Add a migration table to the README: each screen/endpoint, its old home, its new home, done or not.
- Delete the superseded generation once its rows are all done, keeping `design_reference/` as spec.

**Done when.** There is one backend, one frontend, and no "mid-rebuild" sentence.

## 2. Resolve the duplication with `intake`

**Problem.** `../intake` is the same five-step wizard, same Dell styling, same port 8500 backend,
recreated from the same design handoff. Two live copies of one app is how both rot — and this one
has the deeper backend and the 40 recommendations, while that one has cleaner start scripts and
the original `_source/` handoff.

**Do.**
- Make this the canonical copy (it has the roadmap and the `ai-backend`), merge in `intake`'s
  start scripts and its `_source/` handoff, and reduce `intake` to a pointer or delete it.
- Record the decision in both READMEs and in the workspace `CLAUDE.md`.
- Do this before implementing more recommendations, or the fan-out doubles the divergence.

**Done when.** Exactly one directory in the workspace contains a runnable Agent Intake.

## 3. Triage the 40 recommendations into a prioritized few

**Problem.** Forty feature specs, one idea each, with "a first fan-out implementation already
exists across the tree" — meaning some are partly built with no record of which. Forty
undifferentiated ideas isn't a roadmap; it's a reason not to start. Several are also foundational
to the rest (`auth-and-roles`, `intake-status-workflow`, `intake-drafts-persistence`) and cannot
sensibly follow the features that depend on them.

**Do.**
- Add a status line to each recommendation file: `shipped` / `partial` / `next` / `later` /
  `dropped`, plus its dependencies.
- Build the dependency order explicitly: auth and roles, then status workflow, then drafts
  persistence, then everything that assumes a user and a lifecycle.
- Pick five as `next` and move the rest to `later`; put the five in a `ROADMAP.md`.

**Done when.** `recommendations/` has five `next` items in dependency order and no ambiguous state.

## 4. Enforce the wizard's gates server-side

**Problem.** The product is the gating: blockers stop step 2, ≥1 approval and 0 rejections gate
step 3, a justification gates submission. With two backend generations and a frontend rebuild in
flight, that logic almost certainly lives in React state — meaning any client can submit a record
that skipped every checkpoint. 22 test files across the whole repo won't be covering it.

**Do.**
- Implement gate evaluation as a single pure module in the surviving backend and enforce it in the
  submission endpoint; reject with a per-gate error naming what failed.
- Unit-test each gate: blocker present, zero approvals, one rejection, missing justification, no
  contracts, and the happy path.
- Drive the UI's step-advance from the server's response so the two cannot disagree.

**Done when.** A crafted POST that skips exec sign-off is rejected by name.

## 5. Make the Dell design language mechanical

**Problem.** `CLAUDE.md` encodes the conventions as prose plus hard-won gotchas: flat white, Dell
blue `#0672CB`, `#D2D2D2` borders, Roboto, 2–4px radii, no eyebrows/numbering/dividers/pills/serif/
icons, `wzBtn*` class naming because child helmet styles clobber generic names, gap atomics stopping
at `gap24`. That knowledge lives in one file and is applied by hand across a rebuild — and the
workspace has a `dell-clean-design` skill covering the same ground.

**Do.**
- Extract the tokens into one `tokens.css` (custom properties) consumed by the React app, and
  define the larger gaps the runtime lacks in one place.
- Add a lint failing on raw hex colors, `border-radius` outside the allowed set, serif font stacks,
  and the banned patterns, run in CI.
- Reduce `CLAUDE.md`'s conventions section to a pointer at the tokens file and the lint, keeping
  only the genuinely non-mechanical gotchas (the `wzBtn*` reason, the `dc-import` HTTP requirement).

**Done when.** A styling violation fails a lint instead of a review.
