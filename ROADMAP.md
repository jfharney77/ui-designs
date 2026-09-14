# Roadmap

Every file in `recommendations/` carries three lines under its title: a status,
what it depends on, and what is built so far. The status is one of:

- `next`: one of the five below, worked in this order
- `later`: not scheduled; may be partly built (the "Built so far" line says how much)
- `shipped`: the spec's behavior works end to end in the React app and `backend/`
- `dropped`: not doing it, with the reason on the "Built so far" line

Counts: 5 next, 11 later, 19 shipped, 5 dropped.

## Next, in dependency order

Everything past the gates assumes a known user and a lifecycle, so those come first.

1. **[auth-and-roles](recommendations/auth-and-roles.md).** The backend has JWT
   login and three roles. Still to do: bcrypt, user CRUD, a working Sign In in the
   React header, and token-required writes once `DEV_MODE` is off.
2. **[intake-status-workflow](recommendations/intake-status-workflow.md).** Depends
   on 1. The transition graph and audit are server-side already. Still to do:
   return the legal next transitions from the API so the UI renders only those.
3. **[intake-drafts-persistence](recommendations/intake-drafts-persistence.md).**
   Depends on 1 and 2. One unnamed localStorage draft exists. Still to do: named,
   multiple drafts, kept per user.
4. **[intake-dashboard](recommendations/intake-dashboard.md).** Depends on 1 and 2.
   The list and detail endpoints exist. Still to do: the React page, with the
   status actions from 2.
5. **[intake-timeline-audit-log](recommendations/intake-timeline-audit-log.md).**
   Depends on 4. The audit table exists. Still to do: the timeline in the
   dashboard's detail view.

## After that

The `later` items that are already built on the backend and only lack UI
(chat assistant, contract autogeneration, similar search, risk scoring, path
recommendation, notifications admin) are the cheapest to finish. The dashboard
unlocks archive search, comparison, and analytics.
