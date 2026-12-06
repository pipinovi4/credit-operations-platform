# app/storage/s3.py
import os, mimetypes
from io import BytesIO
from uuid import uuid4
from datetime import timedelta
from app.core.settings import settings
from urllib.parse import urlparse
from minio import Minio

_client = None
_client_public = None


def _build_client(endpoint_url: str) -> Minio:
    u = urlparse(endpoint_url)
    endpoint = u.netloc or u.path
    secure = (u.scheme == "https")

    return Minio(
        endpoint=endpoint,
        access_key=settings.S3_ACCESS_KEY,
        secret_key=settings.S3_SECRET_KEY,
        secure=secure,
    )

def get_client() -> Minio:
    u = urlparse(settings.S3_ENDPOINT)
    endpoint = u.netloc or u.path
    return Minio(
        endpoint=endpoint,
        access_key=settings.S3_ACCESS_KEY,
        secret_key=settings.S3_SECRET_KEY,
        secure=(u.scheme == "https"),
    )

def upload_bytes(data: bytes, filename: str, content_type: str | None = None) -> str:
    if not all([settings.S3_BUCKET, settings.S3_PUBLIC_URL]):
        raise RuntimeError("Missing S3 bucket/public url")

    client = get_client()

    # 1. try to derive the extension from the filename
    ext = os.path.splitext(filename)[1].lower()

    # 2. otherwise derive it from content_type
    if not ext and content_type:
        ext = mimetypes.guess_extension(content_type) or ".bin"

    # 3. fallback
    if not ext:
        ext = ".bin"

    # 4. normalize content_type
    content_type = content_type or mimetypes.types_map.get(ext, "application/octet-stream")

    object_name = f"{uuid4()}{ext}"

    client.put_object(
        settings.S3_BUCKET,
        object_name,
        data=BytesIO(data),
        length=len(data),
        content_type=content_type,
    )

    return f"{settings.S3_PUBLIC_URL.rstrip('/')}/{settings.S3_BUCKET}/{object_name}"

def presign_get(object_key: str, expires_seconds: int = 1800) -> str:
    client = get_client()

    url = client.presigned_get_object(
        settings.S3_BUCKET,
        object_key,
        expires=timedelta(seconds=expires_seconds),
    )

    # 🔥 replace the internal URL with the public URL through Nginx
    return url.replace(
        "http://minio:9000",
        settings.S3_PUBLIC_URL.rstrip("/")
    )

def extract_object_key(file_url: str) -> str:
    parsed = urlparse(file_url)
    path = parsed.path
    marker = f"/{settings.S3_BUCKET}/"
    i = path.find(marker)

    if i == -1:
        raise ValueError(f"Cannot extract object key from url: {file_url}")

    return path[i + len(marker):]

def delete_object_by_url(file_url: str) -> None:
    client = get_client()
    object_key = extract_object_key(file_url)
    client.remove_object(settings.S3_BUCKET, object_key)