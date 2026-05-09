# Bitrix24 Integration Setup

## 1) Configure env
Add values to `.env`:
- `B24_WEBHOOK_URL`
- `B24_API_MODE` (`auto|new|legacy`, recommended: `auto`)
- `B24_PROJECT_GROUP_ID`
- Optional custom field envs (`B24_UF_*`) if you created these fields in tasks.
  - include blocker fields: `B24_UF_BLOCKER_OWNER_FIELD`, `B24_UF_UNBLOCK_ETA_FIELD`

## 2) Script
Main CLI:
- `scripts/project-management/bitrix24_pm_sync.py`

## 3) Typical commands
Create epic:
```bash
python3 scripts/project-management/bitrix24_pm_sync.py create-epic \
  --title "Epic: Integrate billing" \
  --description "Stage objective and acceptance" \
  --task-id epic-billing-v1 \
  --kr O1.KR2
```

Create task under epic:
```bash
python3 scripts/project-management/bitrix24_pm_sync.py create-task \
  --title "[TASK 1.2] Implement webhook retries" \
  --parent-id 12345 \
  --task-id webhook-retries-v1 \
  --kr O2.KR1 \
  --dod "tests passed; uat passed" \
  --uat "User sees successful retry flow" \
  --tech-checks "pytest;make agent-eval"
```

Create nested subtask under task:
```bash
python3 scripts/project-management/bitrix24_pm_sync.py create-task \
  --title "[SUBTASK 1.2.1] Add retry backoff and jitter" \
  --parent-id 12346 \
  --task-id webhook-retries-backoff-v1 \
  --kr O2.KR1
```

Update status:
```bash
python3 scripts/project-management/bitrix24_pm_sync.py update-status \
  --bitrix-task-id 12346 \
  --status 3
```

Set blocked metadata while updating status:
```bash
python3 scripts/project-management/bitrix24_pm_sync.py update-status \
  --bitrix-task-id 12346 \
  --status 6 \
  --blocker-owner "API Team" \
  --unblock-eta "2026-05-12"
```

Equivalent make command:
```bash
make b24-update-task-status \
  BITRIX_TASK_ID=12346 \
  STATUS=6 \
  BLOCKER_OWNER="API Team" \
  UNBLOCK_ETA="2026-05-12"
```

Add evidence comment:
```bash
python3 scripts/project-management/bitrix24_pm_sync.py add-comment \
  --bitrix-task-id 12346 \
  --message "Done. commit=abc123 eval=eval/results/....json"
```

Add final result message to task chat:
```bash
python3 scripts/project-management/bitrix24_pm_sync.py add-result \
  --bitrix-task-id 12346 \
  --message "Final result: feature delivered, tests passed, UAT passed"
```

If `tasks.task.chat.message.send` is unavailable on your portal, script automatically falls back to `task.commentitem.add` and still posts `[RESULT] ...` message.
Result checkbox can be marked manually in UI (current process decision).

## 4) Status values note
Bitrix24 task `STATUS` values can differ by API/use-case. Validate status codes in your portal and standardize them in your PM workflow.

## 5) New Tasks API
Starting from `tasks` module version `25.700.0`, comments are moved to task chat and new API format is available with `/rest/api/`.

The script supports this via `B24_API_MODE`:
- `auto` (default): tries `/rest/api/...` first, then `/rest/...`
- `new`: only `/rest/api/...`
- `legacy`: only `/rest/...`

## 6) Naming and hierarchy
Use strict naming and hierarchy rules:
- `docs/project-management/bitrix24-templates/naming-and-hierarchy.md`
