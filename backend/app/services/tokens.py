from datetime import datetime, timedelta, timezone

import jwt
from jwt import InvalidTokenError


ALGORITHM = "HS256"
ISSUER = "plusbar-online"
AUDIENCE = "plusbar-api"


def create_access_token(user_id: int, key: str, expires_in: timedelta) -> str:
    issued_at = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "sub": str(user_id),
            "iss": ISSUER,
            "aud": AUDIENCE,
            "iat": issued_at,
            "exp": issued_at + expires_in,
        },
        key,
        algorithm=ALGORITHM,
    )


def get_token_user_id(token: str, key: str) -> int:
    try:
        claims = jwt.decode(
            token,
            key,
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={"require": ["sub", "iss", "aud", "iat", "exp"], "strict_aud": True},
        )
        user_id = int(claims["sub"])
    except (TypeError, ValueError, OverflowError):
        raise InvalidTokenError from None

    if str(user_id) != claims["sub"] or not 1 <= user_id <= 2_147_483_647:
        raise InvalidTokenError
    return user_id
