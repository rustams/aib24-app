# 0001 - Agent Orchestration Model

- Status: Accepted
- Date: 2026-05-09

## Context
Project requires consistent execution quality, lower token waste, and predictable multi-agent delivery.

## Decision
Adopt `Router -> Workers -> Integrator` as the default execution model, with:
- plan templates and bounded write scopes;
- file-system-first context offloading;
- evaluation gate via `make agent-eval`;
- memory split (`stable` and `ephemeral`).

## Consequences
### Positive
- Better traceability of execution and progress.
- Lower context noise and better reproducibility.
- Stronger alignment between tasks and project goals.

### Negative
- Additional process overhead for small/trivial tasks.
- Requires discipline in maintaining logs and docs.

## Related
- `../execution-model.md`
- `../quality-gates.md`
- `../goals-and-krs.md`
