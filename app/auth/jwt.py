import httpx
from jose import jwt, JWTError
from jose.exceptions import ExpiredSignatureError
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# Cache JWKS in memory — refreshed only on failure
_jwks_cache: dict = {}

bearer_scheme = HTTPBearer()


async def get_jwks() -> dict:
    """Fetch public keys from WSO2 JWKS endpoint."""
    global _jwks_cache
    if _jwks_cache:
        return _jwks_cache
    try:
        # verify=False only if WSO2 uses self-signed cert (dev only)
        async with httpx.AsyncClient(verify=False) as client:
            response = await client.get(settings.WSO2_JWKS_URL)
            response.raise_for_status()
            _jwks_cache = response.json()
            return _jwks_cache
    except Exception as e:
        logger.error(f"Failed to fetch JWKS: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to fetch authentication keys"
        )


async def verify_token(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
) -> dict:
    """
    Dependency — validates WSO2 JWT token.
    Returns the decoded token payload (claims).
    """
    token = credentials.credentials

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # Get WSO2 public keys
        jwks = await get_jwks()

        # Decode and verify the JWT
        payload = jwt.decode(
            token,
            jwks,
            algorithms=["RS256"],
            issuer=settings.WSO2_ISSUER,
            audience=settings.WSO2_AUDIENCE,
            options={
                "verify_aud": bool(settings.WSO2_AUDIENCE),
            }
        )
        return payload

    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except JWTError as e:
        logger.warning(f"JWT validation failed: {e}")
        # Try refreshing JWKS cache in case keys rotated
        global _jwks_cache
        _jwks_cache = {}
        raise credentials_exception
    except Exception as e:
        logger.error(f"Auth error: {e}")
        raise credentials_exception


# Optional: extract current user info from token
async def get_current_user(payload: dict = Depends(verify_token)) -> dict:
    """Returns user info from token claims."""
    return {
        "sub": payload.get("sub"),
        "username": payload.get("username") or payload.get("sub"),
        "scope": payload.get("scope", ""),
    }