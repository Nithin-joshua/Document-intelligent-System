"""Business logic for creating and querying audit logs."""

from typing import List, Optional
import logging
from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog

logger = logging.getLogger("ap_automation.audit_log_service")


def create_audit_log(
    db: Session,
    action: str,
    document_id: Optional[int] = None,
    status_before: Optional[str] = None,
    status_after: Optional[str] = None,
    performed_by: str = "system",
    details: Optional[dict] = None
) -> AuditLog | None:
    """
    Purpose:
        Create and persist a new audit log record in the database.
    Inputs:
        - db (Session): Active database session.
        - action (str): The name of the action performed.
        - document_id (Optional[int]): The ID of the affected document.
        - status_before (Optional[str]): The workflow status of the document before the action.
        - status_after (Optional[str]): The workflow status of the document after the action.
        - performed_by (str): The entity/user role that performed the action.
        - details (Optional[dict]): Additional unstructured dictionary of data.
    Outputs:
        - AuditLog: The newly created and refreshed database model instance.
    """
    # Create the database model instance
    db_log = AuditLog(
        document_id=document_id,
        action=action,
        status_before=status_before,
        status_after=status_after,
        performed_by=performed_by,
        details=details
    )
    
    # Add to transaction session
    try:
        db.add(db_log)
        # Commit transaction to PostgreSQL
        db.commit()
        # Refresh object properties from DB
        db.refresh(db_log)
        return db_log
    except Exception:
        db.rollback()
        logger.exception("Failed to persist audit log for action '%s'", action)
        return None


def get_all_audit_logs(
    db: Session,
    limit: int = 100,
    offset: int = 0
) -> List[AuditLog]:
    """
    Purpose:
        Retrieve all audit logs from the database, ordered by latest timestamp first.
    Inputs:
        - db (Session): Active database session.
        - limit (int): The maximum number of logs to retrieve (default 100).
        - offset (int): The number of logs to skip (default 0).
    Outputs:
        - List[AuditLog]: A list of audit log model instances.
    """
    return (
        db.query(AuditLog)
        .order_by(AuditLog.timestamp.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def get_audit_logs_by_document(
    db: Session,
    document_id: int
) -> List[AuditLog]:
    """
    Purpose:
        Retrieve all audit logs related to a specific document, ordered by latest timestamp first.
    Inputs:
        - db (Session): Active database session.
        - document_id (int): The primary key ID of the target document.
    Outputs:
        - List[AuditLog]: A list of audit log model instances associated with the document.
    """
    return (
        db.query(AuditLog)
        .filter(AuditLog.document_id == document_id)
        .order_by(AuditLog.timestamp.desc())
        .all()
    )
