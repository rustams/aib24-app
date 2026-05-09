# Goals and KRs

## Objective 1: Improve delivery speed with predictable quality
- Owner: Engineering
- Horizon: Q2 2026

### Key Results
1. Reduce median `time_to_validated_result` by 30% from baseline.
2. Reach `first_pass_success_rate >= 75%` for substantial tasks.
3. Keep `rework_rate <= 20%`.

## Objective 2: Reduce context/token waste in agent workflows
- Owner: Engineering
- Horizon: Q2 2026

### Key Results
1. Reduce median `tokens_per_task` by 25% from first baseline.
2. Ensure 100% of large tool outputs are offloaded to `scratch/tool_outputs/`.
3. Keep compaction-trigger incidents below 15% of tasks.

## Objective 3: Keep agents aligned with project goals
- Owner: Tech Lead
- Horizon: Q2 2026

### Key Results
1. 100% of substantial tasks have Router plan files in `scratch/plans/`.
2. 100% of major decisions captured as ADRs.
3. 100% of completed tasks mapped to at least one KR.

## Update Rules
- Update KR status weekly in `progress-log.md`.
- If KR target changes, update this file and link an ADR.
