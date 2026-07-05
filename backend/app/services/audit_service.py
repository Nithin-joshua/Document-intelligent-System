from typing import Optional
from sqlalchemy.orm import Session
from app.services.audit_log_service import create_audit_log

class AuditService:
    """Service wrapper to isolate auditing and trace logs coordination."""
    
    @staticmethod
    def log(
        db: Session,
        action: str,
        invoice_id: Optional[int] = None,
        status_before: Optional[str] = None,
        status_after: Optional[str] = None,
        performed_by: str = "system",
        details: Optional[dict] = None
    ):
        return create_audit_log(
            db=db,
            action=action,
            invoice_id=invoice_id,
            status_before=status_before,
            status_after=status_after,
            performed_by=performed_by,
            details=details
        )
