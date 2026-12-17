import hashlib
import secrets

from django.utils import timezone

from .middleware import get_current_ip


def get_client_ip() -> str | None:
    return get_current_ip()


def mask_aadhaar(aadhaar_or_ref: str) -> str:
    """Return a masked Aadhaar representation such as XXXX-XXXX-1234."""
    digits = "".join(ch for ch in str(aadhaar_or_ref) if ch.isdigit())
    if len(digits) >= 4:
        return f"XXXX-XXXX-{digits[-4:]}"
    return "XXXX-XXXX-0000"


def hash_aadhaar_token(aadhaar_number: str, salt: str = "rationtrack-pds") -> str:
    """One-way SHA-256 verification digest for duplicate detection without storing plaintext."""
    digits = "".join(ch for ch in str(aadhaar_number) if ch.isdigit())
    return hashlib.sha256(f"{salt}:{digits}".encode("utf-8")).hexdigest()


def generate_reference_code(prefix: str) -> str:
    """Generate a unique human-readable reference code like DIST-20261216-A1B2C3."""
    date_part = timezone.now().strftime("%Y%m%d")
    random_part = secrets.token_hex(3).upper()
    return f"{prefix}-{date_part}-{random_part}"
