from fastapi import APIRouter, Depends
from app.dependencies.session import get_session
from app.services import auth_service
from app.schemas.auth import TokenResponse, LoginRequest
from app.core.security import create_access_token
from app.core.security import TokenType

router = APIRouter(tags=["Auth"])

@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    session = Depends(get_session)
):
    customer = await auth_service.authenticate_customer(
        session,
        email = request.email,
        password=request.password
    )

    access_token  = create_access_token(subject_id = customer.id, token_type=TokenType.CUSTOMER)

    return TokenResponse(access_token=access_token)  