# Execution Model

## Default Pattern
Use `Router -> Workers -> Integrator`.

## Router Responsibilities
1. Classify task type (`feature|bug|ops|research|refactor`).
2. Define objective, constraints, non-goals.
3. Split into bounded packages with explicit write scopes.
4. Assign package budgets (`max_input_tokens`, `max_output_tokens`, `max_tool_calls`).

## Worker Responsibilities
1. Execute only within assigned write scope.
2. Save verbose outputs to `scratch/tool_outputs/`.
3. Write structured result to `artifacts/agents/<task-id>/`.

## Integrator Responsibilities
1. Merge worker outputs.
2. Resolve conflicts and run required checks.
3. Produce final report and update memory.

## Alignment Controls
- Every package must map to at least one KR.
- Any out-of-scope change requires explicit note in integrator report.
- Block completion if quality gates are not met.

## Recommended Command Flow
1. `make agent-plan-init TASK_ID=<task-id>`
2. Execute packages and save artifacts.
3. `make agent-eval`
4. Update `progress-log.md` and `risk-register.md` if needed.
