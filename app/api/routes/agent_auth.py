from fastapi import APIRouter, Depends
from app.dependencies.session import get_session
from app.dependencies.auth  import get_current_agent
from app.services import auth_service
from app.schemas.auth import TokenResponse, LoginRequest, AgentMeResponse
from app.core.security import create_access_token, TokenType

router = APIRouter(tags=["Agent Auth"])

@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    session = Depends(get_session)
):
    agent = await auth_service.authenticate_agent(
        session,
        email = request.email,
        password=request.password
    )

    access_token  = create_access_token(subject_id = agent.id, token_type=TokenType.AGENT)

    return TokenResponse(access_token=access_token)  

@router.get("/me", response_model=AgentMeResponse)
async def profile(
    agent = Depends(get_current_agent)
):
    return agent
