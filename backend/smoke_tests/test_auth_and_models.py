from __future__ import annotations

from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.models.entities.applications.application import Application
from app.models.entities.credits.credit import Credit, CreditStatus
from app.permissions.enums import PermissionRole
from app.schemas.auth.confirm_actions import ConfirmPasswordResetRequest
from app.services.auth.password import PasswordService
from app.services.auth.token_manager import TokenManager


def test_access_token_round_trip_preserves_subject_and_type():
    subject = str(uuid4())
    token = TokenManager.encode({"sub": subject}, token_type="access", ttl_seconds=60)

    decoded = TokenManager.decode(token, expected_type="access")

    assert decoded["sub"] == subject
    assert decoded["type"] == "access"
    assert decoded["exp"] > decoded["iat"]


def test_token_encoding_requires_subject():
    with pytest.raises(ValueError, match="Missing .*sub"):
        TokenManager.encode({}, token_type="access")


def test_token_decode_rejects_unexpected_type():
    token = TokenManager.encode({"sub": str(uuid4())}, token_type="refresh", ttl_seconds=60)

    with pytest.raises(ValueError, match="Unexpected token type"):
        TokenManager.decode(token, expected_type="access")


def test_token_decode_rejects_malformed_value():
    with pytest.raises(ValueError, match="Invalid token"):
        TokenManager.decode("not-a-jwt", expected_type="access")


def test_password_hash_is_not_plaintext_and_verifies():
    encoded = PasswordService.hash("correct horse battery staple")

    assert encoded != "correct horse battery staple"
    assert PasswordService.verify("correct horse battery staple", encoded)
    assert not PasswordService.verify("wrong password", encoded)


def test_password_reset_schema_accepts_valid_lengths():
    request = ConfirmPasswordResetRequest(
        password="secret1",
        confirm_password="secret1",
    )

    assert request.password == request.confirm_password


def test_password_reset_schema_rejects_short_password():
    with pytest.raises(ValidationError) as exc_info:
        ConfirmPasswordResetRequest(password="short", confirm_password="short")

    assert {error["loc"][0] for error in exc_info.value.errors()} == {
        "password",
        "confirm_password",
    }


def test_permission_role_contract_is_stable():
    assert {role.value for role in PermissionRole} == {
        "ADMIN",
        "WORKER",
        "BROKER",
        "TEAM_LEAD",
    }


def test_credit_model_hybrid_properties_read_application_data():
    application = Application(
        telegram_id=12345,
        data={
            "full_name": "Ada Lovelace",
            "phone": "+10000000000",
        },
    )
    credit = Credit(application=application)

    assert credit.full_name == "Ada Lovelace"
    assert credit.phone == "+10000000000"


def test_credit_status_wire_values_are_language_neutral():
    assert [status.value for status in CreditStatus] == [
        "new",
        "approved",
        "rejected",
        "treatment",
        "completed",
    ]
