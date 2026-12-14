class AppError(Exception):
    status_code: int = 500
    detail: str = "Something went wrong"

class ThreadNotFound(AppError):
    status_code = 404
    detail = "Thread not found"

class RefundNotFound(AppError):
    status_code = 404
    detail = "Refund not found"

class RefundAlreadyDecided(AppError):
    status_code = 409
    detail = "Refund has already been decided"

class ThreadNotWaiting(AppError):
    status_code = 409
    detail = "Thread is not waiting for a human"

class ThreadNotHuman(AppError):
    status_code = 409
    detail = "Thread is not being handled by a human"

class AgentNotAssigned(AppError):
    status_code = 403
    detail = "Thread is assigned to another agent"

class InvalidEmailOrPassword(AppError):
    status_code = 401
    detail = "Invalid email or password"

class InvalidToken(AppError):
    status_code = 401
    detail = "Invalid token"