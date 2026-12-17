"""Локальное зашифрованное хранилище записей менеджера паролей.

Используется простая учебная схема XOR + SHA-256 + Base64. Это демонстрационная
реализация маскирования и шифрования, а не замена промышленным криптосистемам.
"""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


class VaultError(RuntimeError):
    """Ошибка открытия, чтения или изменения хранилища."""


@dataclass
class VaultEntry:
    """Одна запись менеджера паролей."""

    id: str
    title: str
    username: str
    password: str
    note: str = ""


def _key_from_master(master_password: str) -> bytes:
    if not master_password:
        raise VaultError("Мастер-пароль не может быть пустым")
    return hashlib.sha256(master_password.encode("utf-8")).digest()


def _xor_bytes(data: bytes, key: bytes) -> bytes:
    return bytes(value ^ key[index % len(key)] for index, value in enumerate(data))


def encrypt_entries(entries: list[VaultEntry], master_password: str) -> str:
    """Сериализует и маскирует записи для локального хранения."""

    key = _key_from_master(master_password)
    plain = json.dumps([asdict(entry) for entry in entries], ensure_ascii=False).encode("utf-8")
    salt = secrets.token_bytes(16)
    encrypted = _xor_bytes(plain, hashlib.sha256(key + salt).digest())
    return "PM1:" + base64.b64encode(salt + encrypted).decode("ascii")


def decrypt_entries(payload: str, master_password: str) -> list[VaultEntry]:
    """Расшифровывает содержимое хранилища и проверяет его структуру."""

    key = _key_from_master(master_password)
    if not payload.startswith("PM1:"):
        raise VaultError("Неизвестный формат хранилища")
    try:
        raw = base64.b64decode(payload[4:], validate=True)
        salt, encrypted = raw[:16], raw[16:]
        decoded = _xor_bytes(encrypted, hashlib.sha256(key + salt).digest())
        data: Any = json.loads(decoded.decode("utf-8"))
        if not isinstance(data, list):
            raise ValueError("ожидался список записей")
        return [VaultEntry(**item) for item in data]
    except (ValueError, TypeError, KeyError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise VaultError("Не удалось расшифровать хранилище: неверный мастер-пароль или файл") from error


class VaultStorage:
    """Файловое хранилище записей с шифрованием содержимого."""

    def __init__(self, path: str | Path, master_password: str) -> None:
        self.path = Path(path)
        self.master_password = master_password
        _key_from_master(master_password)

    def load_all(self) -> list[VaultEntry]:
        if not self.path.exists():
            return []
        try:
            payload = self.path.read_text(encoding="utf-8")
            return decrypt_entries(payload, self.master_password)
        except VaultError:
            raise
        except OSError as error:
            raise VaultError("Не удалось прочитать файл хранилища") from error

    def save_all(self, entries: list[VaultEntry]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = encrypt_entries(entries, self.master_password)
        try:
            self.path.write_text(payload, encoding="utf-8")
        except OSError as error:
            raise VaultError("Не удалось сохранить файл хранилища") from error

    def upsert(self, entry: VaultEntry) -> None:
        if not entry.title.strip():
            raise VaultError("Название записи не может быть пустым")
        entries = self.load_all()
        for index, current in enumerate(entries):
            if current.id == entry.id:
                entries[index] = entry
                self.save_all(entries)
                return
        entries.append(entry)
        self.save_all(entries)

    def search(self, query: str = "") -> list[VaultEntry]:
        normalized = query.strip().casefold()
        return [
            entry
            for entry in self.load_all()
            if normalized in entry.title.casefold()
            or normalized in entry.username.casefold()
            or normalized in entry.note.casefold()
        ]

    def delete(self, entry_id: str) -> None:
        entries = self.load_all()
        filtered = [entry for entry in entries if entry.id != entry_id]
        if len(filtered) == len(entries):
            raise VaultError("Запись не найдена")
        self.save_all(filtered)
