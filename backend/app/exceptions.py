import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger("f1_stratpredict")


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    logger.warning("Validation error for %s %s", request.method, request.url.path)
    details = [
        {
            "type": error["type"],
            "loc": error["loc"],
            "msg": error["msg"],
            "input": error.get("input"),
        }
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "error": "validation_error",
            "detail": details,
            "status_code": 422,
        },
    )


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    status_code = getattr(exc, "status_code", 500)
    if status_code >= 500:
        logger.exception("Unhandled backend error for %s", request.url.path)
    else:
        logger.warning(
            "HTTP %s for %s %s",
            status_code,
            request.method,
            request.url.path,
        )
    return JSONResponse(
        status_code=status_code,
        content={
            "error": getattr(exc, "detail", "internal_server_error"),
            "detail": getattr(exc, "detail", "An unexpected error occurred."),
            "status_code": status_code,
        },
    )
