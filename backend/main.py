from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from app.utils.middlewares import AccessTokenMiddleware, WebSocketAuthMiddleware
from app.routes import create_api_router
from app.core.settings import settings
from fastapi.middleware.cors import CORSMiddleware
from slowapi.util import get_remote_address
from app.storage.s3 import get_client
from minio.error import S3Error

import logging


# ---------------------------------------
# Logging
# ---------------------------------------
logger = logging.getLogger("credit_ops.s3")


# Initialize the rate limiter with the key function
limiter = Limiter(key_func=get_remote_address)


def create_app() -> FastAPI:
    app = FastAPI(strict_slashes=False)

    # ---------------------------------------
    # CORS
    # ---------------------------------------
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in settings.ALLOWED_ORIGINS.split(",")],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ---------------------------------------
    # Rate Limiting
    # ---------------------------------------
    app.state.limiter = limiter
    app.add_middleware(SlowAPIMiddleware)

    # ---------------------------------------
    # Custom Middlewares
    # ---------------------------------------
    app.add_middleware(AccessTokenMiddleware)
    app.add_middleware(WebSocketAuthMiddleware)

    # ---------------------------------------
    # Rate limit exception handler
    # ---------------------------------------
    @app.exception_handler(RateLimitExceeded)
    async def rate_limit_handler():
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded"},
        )

    # ---------------------------------------
    # S3 Bucket Verification on Startup
    # ---------------------------------------
    @app.on_event("startup")
    async def verify_s3_bucket():
        try:
            client = get_client()

            exists = client.bucket_exists(settings.S3_BUCKET)

            if not exists:
                logger.critical(
                    "❌ S3 bucket '%s' DOES NOT EXIST. "
                    "Deployment / Infrastructure misconfiguration. "
                    "Application startup aborted.",
                    settings.S3_BUCKET,
                )
                raise RuntimeError(
                    f"S3 bucket '{settings.S3_BUCKET}' does not exist"
                )

            logger.info(
                "✅ S3 bucket '%s' verified successfully.",
                settings.S3_BUCKET,
            )

        except S3Error as e:
            logger.critical(
                "❌ S3 connection error during bucket verification: %s | %s",
                e.code,
                e.message,
            )
            raise

        except Exception as e:
            logger.critical(
                "❌ Unexpected error during S3 verification: %s",
                str(e),
            )
            raise

    # ---------------------------------------
    # Routes
    # ---------------------------------------
    app.include_router(create_api_router())

    return app


application = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:application", host="0.0.0.0", port=8000, reload=False)
