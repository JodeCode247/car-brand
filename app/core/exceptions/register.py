from fastapi import FastAPI
from .handlers import *
from .exception import AppException

def setup_exception_handlers(app: FastAPI):
    app.add_exception_handler(Exception, http_exception_handler)
    app.add_exception_handler(AppException,app_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)

