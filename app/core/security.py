from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError
import jwt
from datetime import datetime, timedelta, timezone
from app.core.config import settings
from app.core.exceptions import InvalidToken

password_hasher = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hasher.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    try: 
        return password_hasher.verify(password, password_hash)
    except UnknownHashError:
        return False

def create_access_token(customer_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)

    payload = {
        "sub": str(customer_id),
        "exp": expire
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm
    )

def decode_access_token(
        token: str
) -> int:
    try: 
        payload = jwt.decode(
                token,
                settings.jwt_secret_key.get_secret_value(),
                algorithms=[settings.jwt_algorithm],
                options={"require": ["exp", "sub"]}
            )
    except jwt.InvalidTokenError:
        raise InvalidToken()
    return int(payload["sub"])