import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from .client import decode_command
from .models import DecodeRequest, DecodeResponse

logger = logging.getLogger(__name__)

limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Linux Command Decoder API starting")
    yield
    logger.info("Linux Command Decoder API shutting down")


app = FastAPI(
    title="Linux Command Decoder",
    description="Decode any Linux command token by token using Claude.",
    version="1.0.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)


@app.get("/health", include_in_schema=False)
async def health() -> dict:
    return {"status": "ok"}


@app.post(
    "/decode",
    response_model=DecodeResponse,
    summary="Decode a Linux command",
    responses={
        400: {"description": "Invalid input"},
        429: {"description": "Rate limit exceeded"},
        500: {"description": "Internal error"},
    },
)
@limiter.limit("20/minute")
async def decode(request: Request, body: DecodeRequest) -> DecodeResponse:
    """
    Accepts a Linux command string and returns a structured breakdown of every
    token — base command, subcommands, short and long flags, arguments, pipes,
    and redirects — with plain-English explanations.
    """
    try:
        return decode_command(body.command)
    except ValueError as exc:
        logger.warning("decode validation error: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": "Could not parse command response."},
        )
    except Exception:
        # SEC-11: never expose stack traces in API responses
        logger.exception("unexpected error in /decode")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "An internal error occurred. Please try again."},
        )
