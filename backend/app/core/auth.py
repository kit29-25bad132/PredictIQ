"""Device API-key authentication for hardware and telemetry write endpoints."""

import logging
import secrets
from typing import Optional

from fastapi import Depends, HTTPException, Request, status

from backend.app.core.config import get_settings

logger = logging.getLogger(__name__)

API_KEY_HEADER = "X-API-Key"

_WARNED_UNCONFIGURED = False


# ---------------------------------------------------------------------------
# Device API-key authentication (unchanged)
# ---------------------------------------------------------------------------

def _warn_unconfigured_once() -> None:
    """Log exactly one startup warning when the write gate is disabled."""
    global _WARNED_UNCONFIGURED
    if not _WARNED_UNCONFIGURED:
        logger.warning(
            "DEVICE_API_KEY is not configured: the API write gate is DISABLED "
            "(anonymous writes accepted). Set DEVICE_API_KEY in production."
        )
        _WARNED_UNCONFIGURED = True


def _extract_api_key(request: Request) -> Optional[str]:
    header_value = request.headers.get(API_KEY_HEADER)
    if header_value:
        return header_value.strip()
    # Devices and curl samples commonly use the standard Bearer scheme; accept
    # it as an alias so firmware needs only one mechanism.
    authorization = request.headers.get("Authorization")
    if authorization and authorization.startswith("Bearer "):
        candidate = authorization[len("Bearer "):].strip()
        return candidate or None
    return None


def require_api_key(request: Request) -> None:
    """FastAPI dependency enforcing the configured API key on write endpoints.

    - Production has no key configured -> 503 (fail closed, never anonymous).
    - Development has no key configured -> gate open (warns once).
    - Missing credential            -> 401 Unauthorized.
    - Wrong credential              -> 403 Forbidden.
    """
    settings = get_settings()
    expected = settings.device_api_key

    if not expected:
        if settings.environment == "production":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="API write gate is not configured on this server.",
            )
        _warn_unconfigured_once()
        return

    supplied = _extract_api_key(request)
    if supplied is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key. Send it in the 'X-API-Key' header.",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    if not secrets.compare_digest(supplied, expected):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key for write access.",
            headers={"WWW-Authenticate": "ApiKey"},
        )


def api_key_dependency() -> Depends:  # pragma: no cover - typing helper
    """Return the dependency instance for router decorators."""
    return Depends(require_api_key)


# Shared dependency instance used by device-facing routers.
write_gate = Depends(require_api_key)
