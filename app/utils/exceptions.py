from fastapi import HTTPException
from starlette.status import HTTP_400_BAD_REQUEST, HTTP_500_INTERNAL_SERVER_ERROR

class PlannerError(Exception):
    def __init__(self, message: str, code: int = HTTP_500_INTERNAL_SERVER_ERROR):
        super().__init__(message)
        self.code = code
        self.message = message

class ValidationError(PlannerError):
    def __init__(self, message: str):
        super().__init__(message, code=HTTP_400_BAD_REQUEST)

class ServiceUnavailableError(PlannerError):
    def __init__(self, message: str):
        super().__init__(message, code=HTTP_500_INTERNAL_SERVER_ERROR)

def http_error(message: str, status_code: int = HTTP_500_INTERNAL_SERVER_ERROR) -> HTTPException:
    return HTTPException(status_code=status_code, detail=message)
