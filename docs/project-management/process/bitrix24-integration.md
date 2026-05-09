# Bitrix24 Integration Setup

## 1) Configure env
Add values to `.env`:
- `B24_WEBHOOK_URL`
- `B24_PROJECT_GROUP_ID`
- Optional custom field envs (`B24_UF_*`) if you created these fields in tasks.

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
  --title "Implement webhook retries" \
  --parent-id 12345 \
  --task-id webhook-retries-v1 \
  --kr O2.KR1 \
  --dod "tests passed; uat passed" \
  --uat "User sees successful retry flow" \
  --tech-checks "pytest;make agent-eval"
```

Update status:
```bash
python3 scripts/project-management/bitrix24_pm_sync.py update-status \
  --bitrix-task-id 12346 \
  --status 3
```

Add evidence comment:
```bash
python3 scripts/project-management/bitrix24_pm_sync.py add-comment \
  --bitrix-task-id 12346 \
  --message "Done. commit=abc123 eval=eval/results/....json"
```

## 4) Status values note
Bitrix24 task `STATUS` values can differ by API/use-case. Validate status codes in your portal and standardize them in your PM workflow.
