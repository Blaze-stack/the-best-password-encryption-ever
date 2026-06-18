import unittest

from main import hash_password, verify_password


class PasswordHashingTests(unittest.TestCase):
    def test_hash_verifies_matching_password(self):
        record = hash_password("safely stored", iterations=100_000, salt=b"0" * 16)
        self.assertTrue(verify_password("safely stored", record))

    def test_hash_rejects_wrong_password(self):
        record = hash_password("safely stored", iterations=100_000, salt=b"0" * 16)
        self.assertFalse(verify_password("wrong password", record))

    def test_invalid_record_is_false(self):
        self.assertFalse(verify_password("anything", "not-a-record"))


if __name__ == "__main__":
    unittest.main()
