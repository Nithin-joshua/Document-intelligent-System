"""API routes for retrieving audit logs."""

from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.audit_log import AuditLogResponse
from app.services.audit_log_service import get_all_audit_logs, get_audit_logs_by_document
from app.auth.dependencies import require_admin
from app.models.user import User

# Initialize router for audit logs
router = APIRouter(
    prefix="/audit-logs",
    tags=["Audit Logs"]
)


@router.get(
    "/",
    response_model=List[AuditLogResponse]
)
def list_audit_logs(
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Purpose:
        Fetch a paginated list of all audit logs.
    Inputs:
        - limit (int): Maximum number of log records to return.
        - offset (int): Number of log records to skip.
        - db (Session): Database connection session.
    Outputs:
        - List[AuditLogResponse]: A list of audit log records.
    """
    return get_all_audit_logs(db=db, limit=limit, offset=offset)


@router.get(
    "/document/{document_id}",
    response_model=List[AuditLogResponse]
)
def get_document_audit_logs(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Purpose:
        Fetch all audit logs related to a specific document.
    Inputs:
        - document_id (int): Database ID of the target document.
        - db (Session): Database connection session.
    Outputs:
        - List[AuditLogResponse]: A list of audit log records associated with the document.
    """
    return get_audit_logs_by_document(db=db, document_id=document_id)
