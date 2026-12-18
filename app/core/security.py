from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError
import jwt
from datetime import datetime, timedelta, timezone
from app.core.config import settings
from app.core.exceptions import InvalidToken
from enum import StrEnum

class TokenType(StrEnum):
    CUSTOMER = "customer"
    AGENT = "agent"

password_hasher = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hasher.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    try: 
        return password_hasher.verify(password, password_hash)
    except UnknownHashError:
        return False

def create_access_token(subject_id: int, token_type: TokenType) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)

    payload = {
        "sub": str(subject_id),
        "exp": expire, 
        "token_type": token_type
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm
    )

def decode_access_token(
        token: str, 
        expected_type: TokenType
) -> int:
    try: 
        payload = jwt.decode(
                token,
                settings.jwt_secret_key.get_secret_value(),
                algorithms=[settings.jwt_algorithm],
                options={"require": ["exp", "sub", "token_type"]}
            )
    except jwt.InvalidTokenError:
        raise InvalidToken()

    if payload["token_type"] != expected_type:
        raise InvalidToken()
    
    return int(payload["sub"])