# Project Management System

## Purpose
This section defines project management workflow for the PM and project admin agent.

Management is split into two synchronized layers:
- Bitrix24: planning, priorities, status, owners, deadlines, visibility.
- Repository: technical execution truth (plans, checks, eval, ADR, memory).

## Artifacts
- `bitrix24-templates/epic-template.md`
- `bitrix24-templates/task-template.md`
- `bitrix24-templates/naming-and-hierarchy.md`
- `process/sync-regulation.md`

## Core Rule
Any substantial delivery item must exist in both layers:
1. Bitrix24 task object with PM metadata.
2. Repo execution artifacts with engineering evidence.
