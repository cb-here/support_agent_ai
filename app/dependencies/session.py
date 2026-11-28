from fastapi import Request

async def get_session(request: Request):
    async with request.app.state.session_factory() as session:
        yield session

def get_session_factory(request: Request):
    return request.app.state.session_factory