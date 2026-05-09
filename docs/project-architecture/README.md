# Project Architecture and Delivery System

## Purpose
This section is the single source of truth for:
- project goals and success criteria;
- architecture and key decisions;
- execution model for agents;
- delivery quality gates;
- progress tracking and risk management.

## Navigation
- `goals-and-krs.md` — objectives, measurable KRs, owners, target dates.
- `execution-model.md` — Router/Workers/Integrator operating model.
- `quality-gates.md` — mandatory checks before completion.
- `progress-log.md` — weekly project progress updates.
- `risk-register.md` — active risks and mitigation plans.
- `architecture/` — C4 + arc42 architecture docs.
- `decisions/` — ADR decision records.
- `templates/` — reusable templates for updates.

## Operating Rules
1. Update docs in the same change as implementation.
2. Every major architecture change must have an ADR.
3. Every task should map to at least one KR.
4. Any deviation from plan must be logged in `progress-log.md`.
5. Closed risks and stale entries should be periodically cleaned up.
