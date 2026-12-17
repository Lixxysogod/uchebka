"""Генерация паролей для менеджера паролей."""

from __future__ import annotations

import secrets
import string
from dataclasses import dataclass


MIN_LENGTH = 4
MAX_LENGTH = 64


@dataclass(frozen=True)
class GenerationOptions:
    length: int = 16
    lowercase: bool = True
    uppercase: bool = True
    digits: bool = True
    special: bool = True


class PasswordGenerationError(ValueError):
    """Ошибка параметров генерации."""


def generate_password(options: GenerationOptions | None = None) -> str:
    options = options or GenerationOptions()
    if not isinstance(options.length, int) or isinstance(options.length, bool):
        raise PasswordGenerationError("Длина должна быть целым числом")
    if not MIN_LENGTH <= options.length <= MAX_LENGTH:
        raise PasswordGenerationError(f"Длина должна быть от {MIN_LENGTH} до {MAX_LENGTH}")

    sets = []
    if options.lowercase:
        sets.append(string.ascii_lowercase)
    if options.uppercase:
        sets.append(string.ascii_uppercase)
    if options.digits:
        sets.append(string.digits)
    if options.special:
        sets.append(string.punctuation)
    if not sets:
        raise PasswordGenerationError("Выберите хотя бы один набор символов")
    if options.length < len(sets):
        raise PasswordGenerationError("Длина недостаточна для выбранных наборов")

    alphabet = "".join(sets)
    result = [secrets.choice(characters) for characters in sets]
    result.extend(secrets.choice(alphabet) for _ in range(options.length - len(result)))
    secrets.SystemRandom().shuffle(result)
    return "".join(result)
