from fastapi import Request
from starlette.requests import HTTPConnection

async def get_session(request: Request):
    async with request.app.state.session_factory() as session:
        yield session

def get_session_factory(request: HTTPConnection):
    return request.app.state.session_factory