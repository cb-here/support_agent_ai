class AppError(Exception):
    status_code: int = 500
    detail: str = "Something went wrong"

class ThreadNotFound(AppError):
    status_code = 404
    detail = "Thread not found"

