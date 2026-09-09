"""Audit log writing service."""
import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog

# Event type constants.
LOGIN_SUCCESS = "LOGIN_SUCCESS"
LOGIN_FAILED = "LOGIN_FAILED"
REGISTER = "REGISTER"
PASSWORD_RESET_REQUEST = "PASSWORD_RESET_REQUEST"
PASSWORD_RESET_CONFIRM = "PASSWORD_RESET_CONFIRM"
ACCOUNT_DELETED = "ACCOUNT_DELETED"
LEDGER_SHARE_APPROVED = "LEDGER_SHARE_APPROVED"
LEDGER_SHARE_REJECTED = "LEDGER_SHARE_REJECTED"
LEDGER_SHARED_USER_REMOVED = "LEDGER_SHARED_USER_REMOVED"
ADMIN_ACTION = "ADMIN_ACTION"


async def write_audit_log(
    db: AsyncSession,
    event_type: str,
    user_id: Optional[uuid.UUID],
    source_ip: Optional[str],
    metadata: Optional[dict] = None,
) -> None:
    """
    Write an audit log entry.

    :param db: AsyncSession database session
    :param event_type: event type constant
    :param user_id: related user ID, or None for unauthenticated failures
    :param source_ip: request source IP
    :param metadata: extra JSON metadata
    """
    log = AuditLog(
        event_type=event_type,
        user_id=user_id,
        source_ip=source_ip,
        extra_data=metadata,
    )
    db.add(log)
    # Do not commit here; callers commit through their own session boundary.
    await db.flush()
