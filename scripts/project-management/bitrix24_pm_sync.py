#!/usr/bin/env python3
"""Bitrix24 PM sync utility using incoming webhook REST API.

This script is intentionally dependency-free (stdlib only).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional


def load_env_file(path: str = ".env") -> None:
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v


def get_required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required env var: {name}")
    return value


def normalize_webhook_base(url: str) -> str:
    base = url.rstrip("/")
    if not base.endswith("/rest") and "/rest/" not in base:
        # Expected full incoming webhook endpoint base like:
        # https://<portal>/rest/<user_id>/<code>/
        pass
    return base + "/"


def call_b24(method: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    base = normalize_webhook_base(get_required_env("B24_WEBHOOK_URL"))
    endpoint = urllib.parse.urljoin(base, f"{method}.json")
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8")
    body = json.loads(raw)
    if "error" in body:
        raise RuntimeError(f"Bitrix24 API error: {body.get('error')} {body.get('error_description', '')}")
    return body


def task_add(fields: Dict[str, Any]) -> Dict[str, Any]:
    return call_b24("tasks.task.add", {"fields": fields})


def task_update(task_id: int, fields: Dict[str, Any]) -> Dict[str, Any]:
    return call_b24("tasks.task.update", {"taskId": task_id, "fields": fields})


def task_get(task_id: int) -> Dict[str, Any]:
    return call_b24("tasks.task.get", {"taskId": task_id})


def task_list(group_id: Optional[int], status: Optional[int]) -> Dict[str, Any]:
    filt: Dict[str, Any] = {}
    if group_id:
        filt["GROUP_ID"] = group_id
    if status is not None:
        filt["REAL_STATUS"] = status
    return call_b24("tasks.task.list", {"filter": filt, "select": ["ID", "TITLE", "REAL_STATUS", "GROUP_ID", "RESPONSIBLE_ID", "UF_AUTO_*"]})


def task_comment_add(task_id: int, message: str) -> Dict[str, Any]:
    return call_b24("task.commentitem.add", {"TASKID": task_id, "fields": {"POST_MESSAGE": message}})


def mk_epic_fields(args: argparse.Namespace) -> Dict[str, Any]:
    fields: Dict[str, Any] = {
        "TITLE": args.title,
        "DESCRIPTION": args.description or "",
        "GROUP_ID": int(get_required_env("B24_PROJECT_GROUP_ID")),
    }
    if args.responsible_id:
        fields["RESPONSIBLE_ID"] = int(args.responsible_id)
    if args.deadline:
        fields["DEADLINE"] = args.deadline
    if args.accomplices:
        fields["ACCOMPLICES"] = [int(x) for x in args.accomplices.split(",") if x.strip()]

    # Custom fields are optional and portal-specific.
    if os.getenv("B24_UF_TASK_ID_FIELD") and args.task_id:
        fields[os.getenv("B24_UF_TASK_ID_FIELD")] = args.task_id
    if os.getenv("B24_UF_KR_LINK_FIELD") and args.kr:
        fields[os.getenv("B24_UF_KR_LINK_FIELD")] = args.kr
    return fields


def mk_task_fields(args: argparse.Namespace) -> Dict[str, Any]:
    fields: Dict[str, Any] = {
        "TITLE": args.title,
        "DESCRIPTION": args.description or "",
        "GROUP_ID": int(get_required_env("B24_PROJECT_GROUP_ID")),
    }
    if args.responsible_id:
        fields["RESPONSIBLE_ID"] = int(args.responsible_id)
    if args.deadline:
        fields["DEADLINE"] = args.deadline
    if args.parent_id:
        fields["PARENT_ID"] = int(args.parent_id)

    if os.getenv("B24_UF_TASK_ID_FIELD") and args.task_id:
        fields[os.getenv("B24_UF_TASK_ID_FIELD")] = args.task_id
    if os.getenv("B24_UF_KR_LINK_FIELD") and args.kr:
        fields[os.getenv("B24_UF_KR_LINK_FIELD")] = args.kr
    if os.getenv("B24_UF_DOD_FIELD") and args.dod:
        fields[os.getenv("B24_UF_DOD_FIELD")] = args.dod
    if os.getenv("B24_UF_UAT_FIELD") and args.uat:
        fields[os.getenv("B24_UF_UAT_FIELD")] = args.uat
    if os.getenv("B24_UF_TECH_CHECKS_FIELD") and args.tech_checks:
        fields[os.getenv("B24_UF_TECH_CHECKS_FIELD")] = args.tech_checks
    if os.getenv("B24_UF_EVIDENCE_FIELD") and args.evidence:
        fields[os.getenv("B24_UF_EVIDENCE_FIELD")] = args.evidence
    return fields


def do_create_epic(args: argparse.Namespace) -> int:
    result = task_add(mk_epic_fields(args))
    task = result.get("result", {}).get("task", {})
    print(json.dumps({"epic_task_id": task.get("id"), "title": args.title}, ensure_ascii=False))
    return 0


def do_create_task(args: argparse.Namespace) -> int:
    result = task_add(mk_task_fields(args))
    task = result.get("result", {}).get("task", {})
    print(json.dumps({"task_id": task.get("id"), "title": args.title}, ensure_ascii=False))
    return 0


def do_update_status(args: argparse.Namespace) -> int:
    fields: Dict[str, Any] = {}
    if args.status is not None:
        fields["STATUS"] = int(args.status)
    if args.evidence and os.getenv("B24_UF_EVIDENCE_FIELD"):
        fields[os.getenv("B24_UF_EVIDENCE_FIELD")] = args.evidence
    if args.kr and os.getenv("B24_UF_KR_LINK_FIELD"):
        fields[os.getenv("B24_UF_KR_LINK_FIELD")] = args.kr
    result = task_update(int(args.bitrix_task_id), fields)
    print(json.dumps({"task_id": args.bitrix_task_id, "updated": result.get("result")}, ensure_ascii=False))
    return 0


def do_add_comment(args: argparse.Namespace) -> int:
    result = task_comment_add(int(args.bitrix_task_id), args.message)
    print(json.dumps({"task_id": args.bitrix_task_id, "comment_result": result.get("result")}, ensure_ascii=False))
    return 0


def do_show_task(args: argparse.Namespace) -> int:
    result = task_get(int(args.bitrix_task_id))
    print(json.dumps(result.get("result", {}), ensure_ascii=False, indent=2))
    return 0


def do_list_tasks(args: argparse.Namespace) -> int:
    gid = int(args.group_id) if args.group_id else None
    status = int(args.status) if args.status is not None else None
    result = task_list(gid, status)
    tasks = result.get("result", {}).get("tasks", [])
    print(json.dumps({"count": len(tasks), "tasks": tasks}, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Bitrix24 project management sync utility")
    sub = p.add_subparsers(dest="cmd", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--task-id", default="", help="Internal repo task_id")
    common.add_argument("--kr", default="", help="KR link/id")
    common.add_argument("--responsible-id", default="", help="Bitrix user id")
    common.add_argument("--deadline", default="", help="Deadline in Bitrix acceptable format")

    epic = sub.add_parser("create-epic", parents=[common], help="Create epic as top-level Bitrix task")
    epic.add_argument("--title", required=True)
    epic.add_argument("--description", default="")
    epic.add_argument("--accomplices", default="")
    epic.set_defaults(func=do_create_epic)

    task = sub.add_parser("create-task", parents=[common], help="Create task under epic or as standalone")
    task.add_argument("--title", required=True)
    task.add_argument("--description", default="")
    task.add_argument("--parent-id", default="", help="Parent epic task id")
    task.add_argument("--dod", default="")
    task.add_argument("--uat", default="")
    task.add_argument("--tech-checks", default="")
    task.add_argument("--evidence", default="")
    task.set_defaults(func=do_create_task)

    status = sub.add_parser("update-status", help="Update Bitrix task status and optional evidence")
    status.add_argument("--bitrix-task-id", required=True)
    status.add_argument("--status", required=True, help="Bitrix task STATUS enum")
    status.add_argument("--evidence", default="")
    status.add_argument("--kr", default="")
    status.set_defaults(func=do_update_status)

    comment = sub.add_parser("add-comment", help="Add comment to Bitrix task")
    comment.add_argument("--bitrix-task-id", required=True)
    comment.add_argument("--message", required=True)
    comment.set_defaults(func=do_add_comment)

    show = sub.add_parser("show-task", help="Show task by id")
    show.add_argument("--bitrix-task-id", required=True)
    show.set_defaults(func=do_show_task)

    ls = sub.add_parser("list-tasks", help="List tasks by group/status")
    ls.add_argument("--group-id", default="")
    ls.add_argument("--status", default="")
    ls.set_defaults(func=do_list_tasks)

    return p


def main() -> int:
    load_env_file(".env")
    parser = build_parser()
    args = parser.parse_args()
    try:
        return int(args.func(args))
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
