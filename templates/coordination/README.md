# Coordination Templates

Standard contracts for `project-admin-agent` and `task-orchestrator` handoff.

- `execution-request.template.json`
- `execution-update.template.json`
- `execution-closure.template.json`

Usage:
1. project-admin-agent creates an execution request.
2. task-orchestrator publishes execution updates.
3. task-orchestrator publishes closure payload with evidence.
4. project-admin-agent updates Bitrix24 and governance docs.
