from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID, uuid4

from app.jobs.payment_reminders import (
    build_payment_reminder_dedupe_key,
    build_payment_reminder_payload,
)
from app.services.rabbitmq.types import RabbitMQExchange, RabbitMQRoutingKey
from app.storage import s3


def test_payment_reminder_dedupe_key_is_stable():
    payment_item_id = uuid4()

    assert build_payment_reminder_dedupe_key(
        payment_item_id=payment_item_id,
        days_left=3,
    ) == f"payment_reminder:{payment_item_id}:3"


def test_payment_reminder_payload_uses_serializable_contract_values():
    log_id, credit_id, item_id = uuid4(), uuid4(), uuid4()

    payload = build_payment_reminder_payload(
        log_id=log_id,
        telegram_user_id=12345,
        credit_id=credit_id,
        payment_item_id=item_id,
        bank_name="Example Bank",
        amount=Decimal("125.50"),
        payment_date=date(2030, 1, 2),
        days_left=1,
        language_code="en",
        full_name="Test Applicant",
    )

    assert payload["type"] == "payment_reminder"
    assert UUID(payload["log_id"]) == log_id
    assert UUID(payload["credit_id"]) == credit_id
    assert UUID(payload["payment_item_id"]) == item_id
    assert payload["payment_date"] == "2030-01-02"
    assert payload["language_code"] == "en"
    assert payload["amount"] == Decimal("125.50")


def test_backend_rabbitmq_contract_points_to_main_route():
    assert RabbitMQExchange.telegram_notifications == "telegram.notifications.exchange"
    assert RabbitMQRoutingKey.telegram_notifications == "telegram.notifications"


class FakeStorageClient:
    def __init__(self):
        self.put_calls = []
        self.remove_calls = []
        self.presign_calls = []

    def put_object(self, bucket, object_name, data, length, content_type):
        self.put_calls.append(
            {
                "bucket": bucket,
                "object_name": object_name,
                "bytes": data.read(),
                "length": length,
                "content_type": content_type,
            }
        )

    def remove_object(self, bucket, object_name):
        self.remove_calls.append((bucket, object_name))

    def presigned_get_object(self, bucket, object_name, expires):
        self.presign_calls.append((bucket, object_name, expires))
        return f"http://minio:9000/{bucket}/{object_name}?signature=test"


def test_s3_upload_writes_bytes_and_returns_public_url(monkeypatch):
    client = FakeStorageClient()
    monkeypatch.setattr(s3, "get_client", lambda: client)

    url = s3.upload_bytes(b"document", "proof.pdf", "application/pdf")

    call = client.put_calls[0]
    assert call["bucket"] == "smoke-bucket"
    assert call["bytes"] == b"document"
    assert call["length"] == 8
    assert call["content_type"] == "application/pdf"
    assert call["object_name"].endswith(".pdf")
    assert url == f"http://test-storage.invalid/smoke-bucket/{call['object_name']}"


def test_s3_delete_extracts_object_key_from_url(monkeypatch):
    client = FakeStorageClient()
    monkeypatch.setattr(s3, "get_client", lambda: client)

    s3.delete_object_by_url(
        "http://test-storage.invalid/smoke-bucket/folder/document.pdf"
    )

    assert client.remove_calls == [
        ("smoke-bucket", "folder/document.pdf")
    ]


def test_s3_presign_rewrites_internal_minio_host(monkeypatch):
    client = FakeStorageClient()
    monkeypatch.setattr(s3, "get_client", lambda: client)

    url = s3.presign_get("document.pdf", expires_seconds=60)

    assert url.startswith("http://test-storage.invalid/smoke-bucket/document.pdf")
    assert client.presign_calls[0][0:2] == ("smoke-bucket", "document.pdf")
    assert int(client.presign_calls[0][2].total_seconds()) == 60
