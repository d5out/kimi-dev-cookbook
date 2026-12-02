import unittest

from kimi_cookbook.redact import _iban_valid, _luhn_valid, _nhs_valid, redact


class RedactTest(unittest.TestCase):
    def test_round_trip(self):
        text = ("NHS 943 476 5919, email a.b@example.com, mobile 07700 900123, "
                "NI AB 12 34 56 C, IBAN GB82 WEST 1234 5698 7654 32, SW1A 1AA, "
                "card 4111 1111 1111 1111, account 12-34-56 12345678")
        r = redact(text)
        for secret in ["9434765919", "943 476 5919", "a.b@example.com", "07700 900123",
                       "AB 12 34 56 C", "GB82 WEST", "SW1A 1AA", "4111 1111", "12345678"]:
            self.assertNotIn(secret, r.text, secret)
        self.assertEqual(r.restore(r.text), text)

    def test_same_value_same_token(self):
        r = redact("x@example.org and again x@example.org")
        self.assertEqual(r.text, "[EMAIL_1] and again [EMAIL_1]")

    def test_invalid_numbers_left_alone(self):
        # Fails NHS checksum, fails Luhn: not personal identifiers.
        r = redact("order 123 456 7890 ref 1234 5678 9012 3456")
        self.assertEqual(r.mapping, {})

    def test_restore_longest_token_first(self):
        emails = " ".join(f"u{i}@x.com" for i in range(1, 12))
        r = redact(emails)
        self.assertEqual(r.restore(r.text), emails)

    def test_validators(self):
        self.assertTrue(_nhs_valid("9434765919"))
        self.assertFalse(_nhs_valid("9434765918"))
        self.assertTrue(_iban_valid("GB82 WEST 1234 5698 7654 32"))
        self.assertFalse(_iban_valid("GB83 WEST 1234 5698 7654 32"))
        self.assertTrue(_luhn_valid("4111 1111 1111 1111"))


if __name__ == "__main__":
    unittest.main()
