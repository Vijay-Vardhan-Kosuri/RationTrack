from apps.common.middleware import get_current_ip

from .models import AuditLog


def record_audit_log(
    *,
    actor,
    action: str,
    target_model: str,
    target_id: str,
    previous_values: dict | None = None,
    new_values: dict | None = None,
    reference_id: str = "",
) -> AuditLog:
    """Create an immutable audit log record."""
    return AuditLog.objects.create(
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        actor_email=getattr(actor, "email", "") or "",
        actor_role=getattr(actor, "role_code", "") or "",
        action=action,
        target_model=target_model,
        target_id=str(target_id),
        previous_values=previous_values or {},
        new_values=new_values or {},
        ip_address=get_current_ip(),
        reference_id=reference_id,
    )
