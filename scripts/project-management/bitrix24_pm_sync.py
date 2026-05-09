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
import urllib.error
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


def api_mode() -> str:
    # new | legacy | auto
    return os.getenv("B24_API_MODE", "auto").strip().lower()


def normalize_webhook_base(url: str, mode: str) -> str:
    base = url.rstrip("/")
    if mode == "legacy":
        return base + "/"
    if mode == "new":
        if "/rest/api/" in base:
            return base + "/"
        if "/rest/" in base:
            return base.replace("/rest/", "/rest/api/") + "/"
        return base + "/"

    # auto: if already new keep it, else prefer new style transformation
    if "/rest/api/" in base:
        return base + "/"
    if "/rest/" in base:
        return base.replace("/rest/", "/rest/api/") + "/"
    return base + "/"


def call_b24(method: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    source = get_required_env("B24_WEBHOOK_URL")
    mode = api_mode()
    modes_to_try: List[str]
    if mode == "auto":
        modes_to_try = ["new", "legacy"]
    else:
        modes_to_try = [mode]

    last_error: Optional[Exception] = None
    for m in modes_to_try:
        base = normalize_webhook_base(source, m)
        if m == "new":
            suffixes = [method, f"{method}.json"]
        elif m == "legacy":
            suffixes = [f"{method}.json", method]
        else:
            suffixes = [method, f"{method}.json"]

        for suffix in suffixes:
            endpoint = urllib.parse.urljoin(base, suffix)
            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                endpoint,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    raw = resp.read().decode("utf-8")
                body = json.loads(raw)
                if "error" in body:
                    raise RuntimeError(f"Bitrix24 API error: {body.get('error')} {body.get('error_description', '')}")
                return body
            except Exception as exc:  # noqa: BLE001
                last_error = exc

    if isinstance(last_error, urllib.error.HTTPError):
        err_raw = last_error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {last_error.code} from Bitrix24: {err_raw}") from last_error
    if last_error:
        raise RuntimeError(str(last_error)) from last_error
    raise RuntimeError("Unknown Bitrix24 call failure")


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

def task_chat_message_send(task_id: int, text: str) -> Dict[str, Any]:
    return call_b24("tasks.task.chat.message.send", {"fields": {"taskId": task_id, "text": text}})

def user_current() -> Dict[str, Any]:
    return call_b24("user.current", {})

def resolve_responsible_id(raw: str) -> int:
    if raw:
        return int(raw)
    result = user_current().get("result", [])
    if isinstance(result, list) and result:
        return int(result[0]["ID"])
    if isinstance(result, dict) and result.get("ID"):
        return int(result["ID"])
    raise RuntimeError("Unable to resolve responsible user id. Pass --responsible-id explicitly.")


def mk_epic_fields(args: argparse.Namespace) -> Dict[str, Any]:
    fields: Dict[str, Any] = {
        "TITLE": args.title,
        "DESCRIPTION": args.description or "",
        "GROUP_ID": int(get_required_env("B24_PROJECT_GROUP_ID")),
    }
    fields["RESPONSIBLE_ID"] = resolve_responsible_id(args.responsible_id)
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
    fields["RESPONSIBLE_ID"] = resolve_responsible_id(args.responsible_id)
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
    if os.getenv("B24_UF_BLOCKER_OWNER_FIELD") and args.blocker_owner:
        fields[os.getenv("B24_UF_BLOCKER_OWNER_FIELD")] = args.blocker_owner
    if os.getenv("B24_UF_UNBLOCK_ETA_FIELD") and args.unblock_eta:
        fields[os.getenv("B24_UF_UNBLOCK_ETA_FIELD")] = args.unblock_eta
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
    if args.blocker_owner and os.getenv("B24_UF_BLOCKER_OWNER_FIELD"):
        fields[os.getenv("B24_UF_BLOCKER_OWNER_FIELD")] = args.blocker_owner
    if args.unblock_eta and os.getenv("B24_UF_UNBLOCK_ETA_FIELD"):
        fields[os.getenv("B24_UF_UNBLOCK_ETA_FIELD")] = args.unblock_eta
    result = task_update(int(args.bitrix_task_id), fields)
    print(json.dumps({"task_id": args.bitrix_task_id, "updated": result.get("result")}, ensure_ascii=False))
    return 0


def do_add_comment(args: argparse.Namespace) -> int:
    result = task_comment_add(int(args.bitrix_task_id), args.message)
    print(json.dumps({"task_id": args.bitrix_task_id, "comment_result": result.get("result")}, ensure_ascii=False))
    return 0

def do_add_result(args: argparse.Namespace) -> int:
    text = args.message.strip()
    if not text:
        raise RuntimeError("Empty result message")
    # Project convention: explicitly mark this as execution result in chat message.
    payload = f"[RESULT] {text}"
    try:
        result = task_chat_message_send(int(args.bitrix_task_id), payload)
        print(
            json.dumps(
                {
                    "task_id": args.bitrix_task_id,
                    "result_message_sent": result.get("result"),
                    "channel": "tasks.task.chat.message.send",
                },
                ensure_ascii=False,
            )
        )
        return 0
    except Exception as exc:  # noqa: BLE001
        # Fallback for portals where the new method is unavailable.
        if "ERROR_METHOD_NOT_FOUND" not in str(exc):
            raise
        legacy = task_comment_add(int(args.bitrix_task_id), payload)
        print(
            json.dumps(
                {
                    "task_id": args.bitrix_task_id,
                    "result_message_sent": legacy.get("result"),
                    "channel": "task.commentitem.add",
                    "fallback_reason": "tasks.task.chat.message.send not available",
                },
                ensure_ascii=False,
            )
        )
    return 0


def do_show_task(args: argparse.Namespace) -> int:
    result = task_get(int(args.bitrix_task_id))
    print(json.dumps(result.get("result", {}), ensure_ascii=False, indent=2))
    return 0


def do_list_tasks(args: argparse.Namespace) -> int:
    gid = int(args.group_id) if args.group_id else None
    status = int(args.status) if args.status else None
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
    task.add_argument("--blocker-owner", default="")
    task.add_argument("--unblock-eta", default="")
    task.set_defaults(func=do_create_task)

    status = sub.add_parser("update-status", help="Update Bitrix task status and optional evidence")
    status.add_argument("--bitrix-task-id", required=True)
    status.add_argument("--status", required=True, help="Bitrix task STATUS enum")
    status.add_argument("--evidence", default="")
    status.add_argument("--kr", default="")
    status.add_argument("--blocker-owner", default="")
    status.add_argument("--unblock-eta", default="")
    status.set_defaults(func=do_update_status)

    comment = sub.add_parser("add-comment", help="Add comment to Bitrix task")
    comment.add_argument("--bitrix-task-id", required=True)
    comment.add_argument("--message", required=True)
    comment.set_defaults(func=do_add_comment)

    result = sub.add_parser("add-result", help="Add final result message to task chat")
    result.add_argument("--bitrix-task-id", required=True)
    result.add_argument("--message", required=True, help="Final result summary to be posted in task chat")
    result.set_defaults(func=do_add_result)

    show = sub.add_parser("show-task", help="Show task by id")
    show.add_argument("--bitrix-task-id", required=True)
    show.set_defaults(func=do_show_task)

    ls = sub.add_parser("list-tasks", help="List tasks by group/status")
    ls.add_argument("--group-id", default=None)
    ls.add_argument("--status", default=None)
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
