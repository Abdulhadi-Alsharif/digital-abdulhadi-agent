"""
task_manager.py
Manages task lifecycle: draft → awaiting_approval → approved → executing → completed/failed.
All tasks are stored in memory. For production, replace with a database.
"""

import uuid
import logging
from datetime import datetime
from typing import Dict, List, Optional
from models import TaskModel, TaskStatus, TaskType

logger = logging.getLogger(__name__)

# In-memory task store (replace with DB in production)
_tasks: Dict[str, TaskModel] = {}


def _now() -> datetime:
    return datetime.utcnow()


def create_email_task(
    title: str,
    recipient_group: str,
    subject: str,
    body: str,
    estimated_recipients: Optional[int] = None,
) -> TaskModel:
    """Create a new email task in AWAITING_APPROVAL state."""
    task_id = str(uuid.uuid4())
    now = _now()

    task = TaskModel(
        id=task_id,
        type=TaskType.EMAIL,
        title=title,
        requested_by="user",
        status=TaskStatus.AWAITING_APPROVAL,
        payload={
            "recipient_group":       recipient_group,
            "subject":               subject,
            "body":                  body,
            "estimated_recipients":  estimated_recipients,
        },
        created_at=now,
        updated_at=now,
        audit_log=[f"[{now.isoformat()}] Task created — awaiting approval."],
    )

    _tasks[task_id] = task
    logger.info("Task created: %s | type: email | group: %s", task_id, recipient_group)
    return task


def get_task(task_id: str) -> Optional[TaskModel]:
    return _tasks.get(task_id)


def list_tasks() -> List[TaskModel]:
    return list(_tasks.values())


def approve_task(task_id: str) -> Optional[TaskModel]:
    task = _tasks.get(task_id)
    if not task:
        return None
    if task.status != TaskStatus.AWAITING_APPROVAL:
        return None

    now = _now()
    task.status             = TaskStatus.APPROVED
    task.approval_timestamp = now
    task.updated_at         = now
    task.audit_log.append(f"[{now.isoformat()}] Task approved by user.")
    logger.info("Task approved: %s", task_id)
    return task


def cancel_task(task_id: str) -> Optional[TaskModel]:
    task = _tasks.get(task_id)
    if not task:
        return None
    if task.status in (TaskStatus.COMPLETED, TaskStatus.FAILED):
        return None

    now = _now()
    task.status     = TaskStatus.CANCELLED
    task.updated_at = now
    task.audit_log.append(f"[{now.isoformat()}] Task cancelled by user.")
    logger.info("Task cancelled: %s", task_id)
    return task


def mark_executing(task_id: str) -> Optional[TaskModel]:
    task = _tasks.get(task_id)
    if not task or task.status != TaskStatus.APPROVED:
        return None
    now = _now()
    task.status     = TaskStatus.EXECUTING
    task.updated_at = now
    task.audit_log.append(f"[{now.isoformat()}] Task execution started.")
    return task


def mark_completed(task_id: str, result: str) -> Optional[TaskModel]:
    task = _tasks.get(task_id)
    if not task:
        return None
    now = _now()
    task.status           = TaskStatus.COMPLETED
    task.execution_result = result
    task.updated_at       = now
    task.audit_log.append(f"[{now.isoformat()}] Task completed: {result}")
    logger.info("Task completed: %s", task_id)
    return task


def mark_failed(task_id: str, reason: str) -> Optional[TaskModel]:
    task = _tasks.get(task_id)
    if not task:
        return None
    now = _now()
    task.status           = TaskStatus.FAILED
    task.execution_result = reason
    task.updated_at       = now
    task.audit_log.append(f"[{now.isoformat()}] Task failed: {reason}")
    logger.warning("Task failed: %s | reason: %s", task_id, reason)
    return task
