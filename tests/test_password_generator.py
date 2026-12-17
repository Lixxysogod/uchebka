import string
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from password_generator import (  # noqa: E402
    GenerationOptions,
    PasswordGenerationError,
    generate_password,
)


class PasswordGeneratorTests(unittest.TestCase):
    def test_default_length(self):
        self.assertEqual(len(generate_password()), 16)

    def test_all_selected_sets_are_present(self):
        password = generate_password(GenerationOptions(length=20))
        self.assertTrue(any(char.islower() for char in password))
        self.assertTrue(any(char.isupper() for char in password))
        self.assertTrue(any(char.isdigit() for char in password))
        self.assertTrue(any(char in string.punctuation for char in password))

    def test_only_digits(self):
        options = GenerationOptions(lowercase=False, uppercase=False, digits=True, special=False)
        self.assertTrue(generate_password(options).isdigit())

    def test_invalid_length(self):
        with self.assertRaises(PasswordGenerationError):
            generate_password(GenerationOptions(length=3))

    def test_empty_alphabet(self):
        options = GenerationOptions(
            length=16,
            lowercase=False,
            uppercase=False,
            digits=False,
            special=False,
        )
        with self.assertRaises(PasswordGenerationError):
            generate_password(options)


if __name__ == "__main__":
    unittest.main()
