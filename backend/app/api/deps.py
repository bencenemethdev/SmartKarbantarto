import logging
import uuid

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import ErrorResponse
from app.infra.database import get_db
from app.infra.models import User
from app.services.ticket_service import decode_access_token

logger = logging.getLogger(__name__)
security = HTTPBearer(auto_error=False)


def setup_logging(level: str = "INFO") -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format='{"level":"%(levelname)s","logger":"%(name)s","message":"%(message)s"}',
    )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    session: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail=ErrorResponse(error={"code": "UNAUTHORIZED", "message": "Bejelentkezés szükséges."}).model_dump(),
        )
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (JWTError, ValueError, KeyError):
        raise HTTPException(
            status_code=401,
            detail=ErrorResponse(error={"code": "INVALID_TOKEN", "message": "Érvénytelen token."}).model_dump(),
        ) from None

    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=401,
            detail=ErrorResponse(error={"code": "USER_NOT_FOUND", "message": "Felhasználó nem található."}).model_dump(),
        )
    return user


def require_roles(*roles: str):
    async def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(
                status_code=403,
                detail=ErrorResponse(
                    error={"code": "FORBIDDEN", "message": "Nincs jogosultság ehhez a művelethez."}
                ).model_dump(),
            )
        return user

    return checker


async def add_request_id(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    request.state.request_id = request_id
    logger.info("request_started path=%s method=%s request_id=%s", request.url.path, request.method, request_id)
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response
