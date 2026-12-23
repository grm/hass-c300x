"""Eliot cloud helpers: client certificate request and account limit."""
from __future__ import annotations

import pytest
from cryptography import x509
from cryptography.x509.oid import NameOID

from custom_components.doorentry.eliot import (
    MAX_COMMON_NAME_LENGTH,
    EliotSipAccountError,
    generate_key_and_csr,
)

from .conftest import ACCOUNT


def test_csr_uses_the_sip_account_as_common_name() -> None:
    key_pem, csr_pem = generate_key_and_csr(ACCOUNT)
    assert key_pem.startswith("-----BEGIN PRIVATE KEY-----")
    csr = x509.load_pem_x509_csr(csr_pem.encode())
    assert csr.is_signature_valid
    assert csr.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value == ACCOUNT


def test_account_at_the_limit_is_accepted() -> None:
    account = "a" * MAX_COMMON_NAME_LENGTH
    _, csr_pem = generate_key_and_csr(account)
    csr = x509.load_pem_x509_csr(csr_pem.encode())
    assert csr.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value == account


@pytest.mark.parametrize(
    "account",
    ["", "a" * (MAX_COMMON_NAME_LENGTH + 1), "user-HOMEASSISTANT@" + "g" * 40 + ".bs.iotleg.com"],
)
def test_account_outside_the_limit_raises_eliot_error(account: str) -> None:
    with pytest.raises(EliotSipAccountError, match=f"{len(account)} characters"):
        generate_key_and_csr(account)
