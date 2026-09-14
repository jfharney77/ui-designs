# Auth and Roles

- **Status:** next (1 of 5)
- **Depends on:** intake-backend-api
- **Built so far:** backend only: `/api/auth/login`, `/api/auth/me`, three seeded roles, role checks on status and admin routes. Missing: bcrypt, user CRUD, refresh cookie, a working Sign In in the React header, and `POST /api/intakes` still accepts anonymous writes while `DEV_MODE=1` (the default).

## Summary
Username/password sign-in with three roles — submitter, approver, admin — so the intake flow can enforce who does what. Approvers act on Exec Sign-off; admins see and manage every intake.

## Problem
The wizard is anonymous. Anyone can walk through Exec Sign-off, and there is no record of who submitted or approved an intake. The header's "Sign In" text is inert.

## Proposed solution
Follow the existing simple-auth pattern (username/password JWT for FastAPI, admin user management). The backend from intake-backend-api.md gains `/api/auth/login`, `/api/auth/me`, and admin-only user CRUD. The static frontend stores the JWT in memory (not localStorage), attaches it to API calls, and adapts what it renders:

- Signed-out: wizard is read-only; Continue buttons disabled with a plain sentence prompting sign-in.
- Submitter: full wizard except step 3 shows "Awaiting executive sign-off" instead of approval actions; submissions are stamped with their identity.
- Approver: on step 3, sees Approve / Return with comment actions for intakes assigned to them.
- Admin: everything above, plus access to all intakes and user management.

Role checks are enforced server-side on every endpoint; the frontend role logic is presentation only.

## Inputs / Outputs
- `POST /api/auth/login` {username, password} → {access_token, role, display_name}; bcrypt-hashed passwords.
- `GET /api/auth/me` → current identity; used on page load to restore session from a refresh token cookie (httpOnly).
- `POST /api/intakes` now requires a valid token; server records `submitted_by`.
- `POST /api/intakes/{id}/signoff` {decision: "approved" | "returned", comment} — approver/admin only; appended to an audit list on the intake.
- Users table: id, username, password_hash, role, display_name, active.

## UI
The header's "Sign In" becomes a working control: clicking it shows a plain white sign-in card (gray #D2D2D2 borders, 2px-radius inputs, solid #0672CB submit button, red #CE1126 error sentences). Signed in, the header shows the display name and a Sign out text button in the same muted style. Step 3 for approvers shows two buttons — Approve (primary blue) and Return (white/blue outline) — plus a comment textarea, all matching existing form styles. No pills, no icons; role is conveyed by what is shown, not by badges.

## Implementation notes
- JWT access token ~15 min, refresh via httpOnly cookie; CORS locked to the app origin with credentials.
- Seed one admin from environment variables on first run; admins create other users.
- The wizard's logic class gains an `auth` slice of state (`role`, `name`, `token`) and computes visibility flags in `renderVals` — template holes stay dotted lookups.
- Keep sign-off history server-side; the frontend never trusts its own role flags.

## Effort
M — standard auth plumbing on both sides plus role-conditional rendering in three places.
