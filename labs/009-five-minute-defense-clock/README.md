# Lab 009 — The Five-Minute Defense Clock

**When a credential alert arrives, what can you safely do in five minutes—and how will you know it worked?**

This Lab is an educational defender-only tabletop for fictional **Cedar Quill Markets**. A simulated alert says a service credential may have been exposed. The reader chooses defensive actions that advance a deterministic clock, then reads a five-minute debrief.

## Local URL

http://127.0.0.1:8080/labs/five-minute-defense-clock

## Educational objective

Practice three questions under a five-minute exercise constraint:

1. Who owns the credential and what depends on it?
2. What bounded containment decision can you make without improvising a destructive revoke?
3. What independent evidence shows the decision worked?

Five minutes is an exercise constraint, not a universal SLA.

## Presets

1. `owner_unknown` — ownership and dependencies are missing; discovery consumes time.
2. `production_dependency` — owner known; outright revoke risks checkout disruption; prefer a preapproved narrower restriction.
3. `verification_gap` — restriction claimed; independent evidence incomplete; applied ≠ verified.

## Rules

- Simulated clock only; choices advance time by documented amounts.
- Milestones: Alert acknowledged, Containment applied, Containment verified.
- Results count by completion time: at or before 05:00 counts; 05:01 or later is not credited.
- Acknowledgement, closed tickets, and control self-messages are not independent proof.
- Missing evidence never becomes a verified result.
- Applying a disruptive revoke is not the same as safe or verified containment.
- Every API response includes `execution: not_performed`.

## API

- `GET /api/labs/009/presets`
- `GET /api/labs/009/presets/{preset_id}`
- `POST /api/labs/009/start`
- `POST /api/labs/009/step`

## Related Lab

Independent verification continues the lesson from [Lab 007 — Containment Assurance](/labs/containment-assurance).

## Safety limitations

- Fictional Cedar Quill Markets data only.
- No scanning, exploit steps, credential discovery against real systems, external calls, or live revocation.
- No real security integration is invoked.

## Local testing

```bash
.venv/bin/python -m pytest labs/009-five-minute-defense-clock/tests -q
```
