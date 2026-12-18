from fastapi import Depends
from app.dependencies.session import get_session
from fastapi.security import HTTPBearer
from app.db.models import Customer, Agent
from app.core.exceptions import InvalidToken
from app.core.security import decode_access_token, TokenType
from app.repositories import customer_repository, agent_repository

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

async def get_current_agent(
        credentials  = Depends(bearer_scheme),
        session = Depends(get_session)
) -> Agent:
    if credentials is None: 
        raise InvalidToken()

    agent_id = decode_access_token(credentials.credentials, expected_type=TokenType.AGENT)

    agent = await agent_repository.get_agent_by_id(
        session,
        agent_id,
        is_active=True
    )


    if agent is None:
        raise InvalidToken()

    return agent