from django.db.models import QuerySet

from apps.accounts.models import User
from apps.authorization.models import Permission, Role, RolePermission, UserRole

DEFAULT_ROLE_DEFINITIONS = [
    (
        "SUPER_ADMIN",
        "Super Admin",
        1,
        "Highest-level system administrator with full access.",
    ),
    (
        "STATE_ADMIN",
        "State Administrator",
        2,
        "Manages state-level PDS operations and district admins.",
    ),
    (
        "DISTRICT_OFFICER",
        "District Supply Officer",
        3,
        "Manages assigned district operations, stock transfers, and shops.",
    ),
    (
        "MANDAL_OFFICER",
        "Mandal/Taluk Supply Officer",
        4,
        "Manages assigned mandal, verifies beneficiaries, monitors shops.",
    ),
    (
        "WAREHOUSE_MANAGER",
        "Warehouse Manager",
        5,
        "Manages assigned warehouses, batches, incoming/outgoing stock.",
    ),
    (
        "SHOP_DEALER",
        "Fair Price Shop Dealer",
        6,
        "Manages assigned fair price shop, inventory, and ration distribution.",
    ),
    (
        "PDS_INSPECTOR",
        "PDS Inspector",
        7,
        "Inspects ration shops, verifies records, submits compliance reports.",
    ),
    (
        "BENEFICIARY",
        "Beneficiary",
        8,
        "Views personal ration card, entitlements, distribution history, and files grievances.",
    ),
]

DEFAULT_PERMISSION_DEFINITIONS = [
    ("users.manage", "Manage Users", "accounts"),
    ("roles.manage", "Manage Roles & Permissions", "authorization"),
    ("beneficiaries.view", "View Beneficiaries", "beneficiaries"),
    ("beneficiaries.create", "Register Beneficiaries", "beneficiaries"),
    ("beneficiaries.approve", "Approve Beneficiaries", "beneficiaries"),
    ("ration_cards.manage", "Manage Ration Cards", "ration_cards"),
    ("commodities.manage", "Manage Commodities", "commodities"),
    ("warehouses.manage", "Manage Warehouses", "warehouses"),
    ("shops.manage", "Manage Fair Price Shops", "ration_shops"),
    ("allocations.request", "Request Stock Allocations", "allocations"),
    ("allocations.approve", "Approve Stock Allocations", "allocations"),
    ("entitlements.generate", "Generate Monthly Entitlements", "entitlements"),
    ("distributions.create", "Record Ration Distributions", "distributions"),
    ("grievances.submit", "Submit Grievances", "grievances"),
    ("grievances.resolve", "Resolve Grievances", "grievances"),
    ("inspections.conduct", "Conduct Shop Inspections", "inspections"),
    ("reports.view", "View & Export Reports", "reports"),
    ("audit.view", "View Audit Logs", "audit"),
]

ROLE_PERMISSION_MAP = {
    "SUPER_ADMIN": [p[0] for p in DEFAULT_PERMISSION_DEFINITIONS],
    "STATE_ADMIN": [
        "users.manage",
        "beneficiaries.view",
        "beneficiaries.approve",
        "ration_cards.manage",
        "commodities.manage",
        "warehouses.manage",
        "shops.manage",
        "allocations.approve",
        "entitlements.generate",
        "grievances.resolve",
        "reports.view",
        "audit.view",
    ],
    "DISTRICT_OFFICER": [
        "users.manage",
        "beneficiaries.view",
        "beneficiaries.create",
        "beneficiaries.approve",
        "ration_cards.manage",
        "shops.manage",
        "allocations.request",
        "allocations.approve",
        "entitlements.generate",
        "grievances.resolve",
        "reports.view",
        "audit.view",
    ],
    "MANDAL_OFFICER": [
        "beneficiaries.view",
        "beneficiaries.create",
        "beneficiaries.approve",
        "ration_cards.manage",
        "allocations.request",
        "grievances.resolve",
        "reports.view",
    ],
    "WAREHOUSE_MANAGER": [
        "warehouses.manage",
        "allocations.request",
        "reports.view",
    ],
    "SHOP_DEALER": [
        "beneficiaries.view",
        "allocations.request",
        "distributions.create",
        "grievances.resolve",
        "reports.view",
    ],
    "PDS_INSPECTOR": [
        "beneficiaries.view",
        "inspections.conduct",
        "grievances.resolve",
        "reports.view",
    ],
    "BENEFICIARY": [
        "grievances.submit",
    ],
}


def ensure_default_rbac() -> None:
    """Idempotently seed default roles, permissions, and mappings."""
    perm_map = {}
    for code, name, module in DEFAULT_PERMISSION_DEFINITIONS:
        perm, _ = Permission.objects.get_or_create(
            code=code, defaults={"name": name, "module": module}
        )
        perm_map[code] = perm

    for code, name, level, desc in DEFAULT_ROLE_DEFINITIONS:
        role, _ = Role.objects.get_or_create(
            code=code,
            defaults={"name": name, "hierarchy_level": level, "description": desc},
        )
        for p_code in ROLE_PERMISSION_MAP.get(code, []):
            if p_code in perm_map:
                RolePermission.objects.get_or_create(
                    role=role, permission=perm_map[p_code]
                )


def assign_role_to_user(
    user: User, role_code: str, assigned_by: User | None = None
) -> UserRole | None:
    role = Role.objects.filter(code=role_code).first()
    if not role:
        return None
    user.role_code = role_code
    user.save(update_fields=["role_code", "updated_at"])
    user_role, _ = UserRole.objects.update_or_create(
        user=user,
        role=role,
        defaults={"is_active": True, "assigned_by": assigned_by},
    )
    return user_role


def scope_queryset_for_user(
    qs: QuerySet,
    user: User,
    state_field="state",
    district_field="district",
    mandal_field="mandal",
) -> QuerySet:
    """Apply organizational location scoping to a queryset based on the user's role."""
    if not user or not user.is_authenticated:
        return qs.none()
    if user.is_super_admin:
        return qs
    if user.role_code == "STATE_ADMIN" and user.state_id:
        return qs.filter(**{f"{state_field}_id": user.state_id})
    if user.role_code == "DISTRICT_OFFICER" and user.district_id:
        return qs.filter(**{f"{district_field}_id": user.district_id})
    if user.role_code in ("MANDAL_OFFICER", "PDS_INSPECTOR") and user.mandal_id:
        return qs.filter(**{f"{mandal_field}_id": user.mandal_id})
    if (
        user.role_code in ("DISTRICT_OFFICER", "MANDAL_OFFICER", "PDS_INSPECTOR")
        and user.district_id
    ):
        return qs.filter(**{f"{district_field}_id": user.district_id})
    if user.role_code == "WAREHOUSE_MANAGER" and user.district_id:
        return qs.filter(**{f"{district_field}_id": user.district_id})
    if user.role_code == "SHOP_DEALER" and user.mandal_id:
        return qs.filter(**{f"{mandal_field}_id": user.mandal_id})
    if user.role_code == "BENEFICIARY":
        return qs.filter(id=user.id) if qs.model is User else qs.none()
    return qs
