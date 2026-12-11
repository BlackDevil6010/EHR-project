"""
AES-256-GCM Field-Level Encryption for MediLink EHR sensitive patient fields.
Backward-compatible with existing plaintext rows: values encrypted by this module
carry the 'enc::v1::' prefix and are decrypted transparently on read.
"""

import base64
import hashlib
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings
from django.db import models

ENC_PREFIX = "enc::v1::"


def _derive_key(secret: str) -> bytes:
    return hashlib.sha256(secret.encode("utf-8")).digest()


def _get_primary_key() -> bytes:
    raw_secret = os.environ.get("FIELD_ENCRYPTION_KEY")
    if not raw_secret:
        # Dedicated dev fallback so rotating Django SECRET_KEY does not break local dev decryption
        raw_secret = getattr(settings, "FIELD_ENCRYPTION_KEY", None) or "medilink-dev-field-encryption-key"
    return _derive_key(raw_secret)


def _get_decryption_keys() -> list[bytes]:
    keys = [_get_primary_key()]
    fallback_csv = os.environ.get("FIELD_ENCRYPTION_FALLBACK_KEYS", "")
    for item in fallback_csv.split(","):
        item = item.strip()
        if item:
            keys.append(_derive_key(item))
    django_secret = getattr(settings, "SECRET_KEY", None)
    if django_secret:
        keys.append(_derive_key(django_secret))
    return keys


def encrypt_value(plaintext: str) -> str:
    if plaintext is None or plaintext == "":
        return plaintext
    if isinstance(plaintext, str) and plaintext.startswith(ENC_PREFIX):
        return plaintext
    key = _get_primary_key()
    nonce = os.urandom(12)
    aesgcm = AESGCM(key)
    ct = aesgcm.encrypt(nonce, str(plaintext).encode("utf-8"), None)
    token = base64.urlsafe_b64encode(nonce + ct).decode("ascii")
    return f"{ENC_PREFIX}{token}"


def decrypt_value(ciphertext: str) -> str:
    if ciphertext is None or not isinstance(ciphertext, str):
        return ciphertext
    if not ciphertext.startswith(ENC_PREFIX):
        return ciphertext
    try:
        raw = base64.urlsafe_b64decode(ciphertext[len(ENC_PREFIX):].encode("ascii"))
        nonce, ct = raw[:12], raw[12:]
    except Exception:
        return ciphertext

    for key in _get_decryption_keys():
        try:
            return AESGCM(key).decrypt(nonce, ct, None).decode("utf-8")
        except Exception:
            continue
    return ciphertext


class EncryptedTextField(models.TextField):
    """TextField that transparently encrypts/decrypts values using AES-256-GCM."""

    def get_prep_value(self, value):
        value = super().get_prep_value(value)
        if value is None:
            return value
        return encrypt_value(value)

    def from_db_value(self, value, expression, connection):
        return decrypt_value(value)

    def to_python(self, value):
        value = super().to_python(value)
        return decrypt_value(value)


class EncryptedCharField(models.CharField):
    """CharField that transparently encrypts/decrypts values using AES-256-GCM."""

    def get_prep_value(self, value):
        value = super().get_prep_value(value)
        if value is None:
            return value
        return encrypt_value(value)

    def from_db_value(self, value, expression, connection):
        return decrypt_value(value)

    def to_python(self, value):
        value = super().to_python(value)
        return decrypt_value(value)
