from fastapi import Request
from fastapi.responses import JSONResponse
from .exception import AppException
from fastapi.exceptions import RequestValidationError



async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.error_code,
            "message": exc.message
        }
    )

async def http_exception_handler(request: Request, exc: Exception):    
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred. Please try again later."
        }
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    errors = exc.errors()
    message = errors[0]["msg"].replace("Value error, ", "")

    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": "VALIDATION_ERROR",
            "message": message,   # first validation error
            # "details": errors,
        },
    )