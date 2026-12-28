"""Centralized organization-scoped authorization policy."""
from fastapi import HTTPException


ROLE_PERMISSIONS: dict[str, frozenset[str]] = {
    "owner": frozenset({
        "organization.members.read",
        "organization.members.manage",
        "research.read",
        "research.write",
        "audit.read",
        "integration.read",
        "integration.replay",
    }),
    "admin": frozenset({
        "organization.members.read",
        "research.read",
        "research.write",
        "audit.read",
        "integration.read",
        "integration.replay",
    }),
    "member": frozenset({
        "research.read",
        "research.write",
        "integration.read",
    }),
    "viewer": frozenset({
        "research.read",
        "integration.read",
    }),
}


def require_permission(membership, permission: str) -> None:
    permissions = ROLE_PERMISSIONS.get(membership.role, frozenset())
    if permission not in permissions:
        raise HTTPException(status_code=403, detail="Insufficient organization permission")
