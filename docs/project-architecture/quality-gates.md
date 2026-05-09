# Quality Gates

A task is considered complete only if all required gates pass.

## Gate 1: Scope and Plan
- Router plan exists in `scratch/plans/`.
- Task packages include write scope and acceptance criteria.
- Task is mapped to KR.

## Gate 2: Implementation Hygiene
- Changes are limited to intended scope.
- No unresolved merge conflict markers.
- No silent fallback behavior without documentation.

## Gate 3: Verification
- Relevant tests/checks executed.
- Failures are documented with explicit risk notes.

## Gate 4: Evaluation
- `make agent-eval` executed.
- Eval report exists in `eval/results/`.
- No critical score regression vs previous baseline.

## Gate 5: Documentation and Memory
- Architecture or behavior changes reflected in docs.
- Major decisions documented in ADR.
- Ephemeral/stable memory updated when applicable.

## Gate 6: Delivery Report
Final report includes:
1. changed files;
2. checks run;
3. eval result;
4. known risks;
5. next steps.
