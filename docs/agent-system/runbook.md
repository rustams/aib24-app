# Agent Runbook

## 1. Intake
1. Capture objective and constraints.
2. Classify task type.
3. Set risk level and required checks.

## 2. Plan
1. Create plan file in `scratch/plans/<date>-<task-id>.md`.
2. Split into bounded subtasks with owners and write scopes.
3. Assign budgets and stop criteria.

## 3. Execute
1. Workers execute in parallel when write scopes are disjoint.
2. Save long outputs to `scratch/tool_outputs/`.
3. Save worker result files to `artifacts/agents/<task-id>/`.

## 4. Integrate
1. Merge outputs.
2. Run required checks.
3. Record integration notes and unresolved risks.

## 5. Evaluate
1. Run `python3 scripts/agent-system/eval_runner.py --cases eval/cases/baseline.jsonl`.
2. Save output JSON to `eval/results/`.
3. Compare against previous run.

## 6. Memory Update
1. Add short ephemeral note.
2. Promote to stable memory only when validated.

## 7. Close
1. Produce final summary with:
   - changes;
   - checks;
   - known risks;
   - next actions.
