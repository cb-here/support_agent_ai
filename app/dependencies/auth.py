from fastapi import Depends
from app.dependencies.session import get_session
from fastapi.security import HTTPBearer
from app.db.models import Customer
from app.core.exceptions import InvalidToken
from app.core.security import decode_access_token
from app.repositories import customer_repository
from app.core.security import TokenType

bearer_scheme = HTTPBearer(auto_error=False)

async def get_current_customer(
        credentials = Depends(bearer_scheme),
        session = Depends(get_session)
) -> Customer:
    if credentials is None: 
        raise InvalidToken()

    customer_id = decode_access_token(credentials.credentials, expected_type=TokenType.CUSTOMER)

    customer = await customer_repository.get_customer_by_id(
        session,
        customer_id
    )

    if customer is None: 
        raise InvalidToken()

    return customer