from __future__ import annotations

import unittest

from backend.app.services.st_text import e2e_token_budget, mt_token_budget, norm_light


class NormLightTests(unittest.TestCase):
    def test_removes_diacritics_tatweel_and_punctuation(self) -> None:
        self.assertEqual(norm_light("شُكْراً، بَرْشَا!"), "شكرا برشا")
        self.assertEqual(norm_light("بـــرشا"), "برشا")

    def test_converts_arabic_digits_and_lowercases_latin(self) -> None:
        self.assertEqual(norm_light("عندي ٣ Questions"), "عندي 3 questions")
        self.assertEqual(norm_light("۱۲"), "12")

    def test_keeps_inner_apostrophes_only(self) -> None:
        self.assertEqual(norm_light("C’est l'idée"), "c'est l'idée")
        self.assertEqual(norm_light("il dit 'bonjour'"), "il dit bonjour")

    def test_empty_and_whitespace(self) -> None:
        self.assertEqual(norm_light("  ... "), "")
        self.assertEqual(norm_light("a_b\n c"), "a b c")


class TokenBudgetTests(unittest.TestCase):
    def test_e2e_budget_matches_notebook(self) -> None:
        # valeurs affichées par le notebook 02 (§9.1) : borne(5 s) = 46, borne(20 s) = 151
        self.assertEqual(e2e_token_budget(5), 46)
        self.assertEqual(e2e_token_budget(20), 151)
        self.assertEqual(e2e_token_budget(1000), 440)

    def test_mt_budget(self) -> None:
        self.assertEqual(mt_token_budget(10), 36)
        self.assertEqual(mt_token_budget(200), 256)


if __name__ == "__main__":
    unittest.main()
