from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Customer, Agent
from app.core.exceptions import InvalidEmailOrPassword
from app.repositories import customer_repository, agent_repository
from app.core.security import verify_password, hash_password

DUMMY_HASH = hash_password("moral_orel_go_watch_it")


async def authenticate_customer(
        session: AsyncSession,
        email: str,
        password: str
) -> Customer:
    customer = await customer_repository.get_customer_by_email(
        session,
        email
    )

    if customer is None:
        verify_password(password, DUMMY_HASH)
        raise InvalidEmailOrPassword()

    if not verify_password(password, customer.password_hash):
        raise InvalidEmailOrPassword()

    return customer
    
async def authenticate_agent(
        session: AsyncSession,
        email: str,
        password: str
) -> Agent:
    agent = await agent_repository.get_agent_by_email(
        session,
        email,
        is_active=True
    )

    if agent is None: 
        verify_password(password, DUMMY_HASH)
        raise InvalidEmailOrPassword()

    if not verify_password(password, agent.password_hash):
        raise InvalidEmailOrPassword()

    return agent