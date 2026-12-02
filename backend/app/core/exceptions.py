import logging
from fastapi import Request
from fastapi.responses import JSONResponse
logger = logging.getLogger("arth")

async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled application error")
    return JSONResponse(status_code=500, content={"success": False, "message": "Internal server error", "data": None})
