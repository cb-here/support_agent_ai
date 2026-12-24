from  sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Customer
from app.core.security import decode_access_token, TokenType
from app.core.exceptions import InvalidToken
from app.repositories import customer_repository

async def get_customer_from_token(
        session: AsyncSession,
        token: str | None
) -> Customer | None:
    if token is None:
        return None

    try:
        customer_id = decode_access_token(token, expected_type=TokenType.CUSTOMER)
    except InvalidToken:
        return None

    customer =  await customer_repository.get_customer_by_id(
        session,
        customer_id
    )

    return customer