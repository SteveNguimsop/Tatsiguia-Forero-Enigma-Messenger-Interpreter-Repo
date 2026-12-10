import random
import unittest

from KRotatingCaesarCipher import KRotatingCaesarCipher
from RotatingCaesarCipher import RotatingCaesarCipher


class TestKCipher(unittest.TestCase):
    def test_professor_two_keys(self):
        self.assertEqual(KRotatingCaesarCipher(2).encrypt('AAAAAA', (3, 5)), 'DFGKJP')

    def test_professor_three_keys(self):
        self.assertEqual(KRotatingCaesarCipher(3).encrypt('AAAAAA', (3, 5, 2)), 'DFCGKE')

    def test_one_key_matches_original_every_shift(self):
        for shift in range(26):
            with self.subTest(shift=shift):
                text = '[Alice]: Hello, Bob! 123\nCafé Ω'
                self.assertEqual(KRotatingCaesarCipher().encrypt(text, (shift,)),
                                 RotatingCaesarCipher().encrypt(text, shift))

    def test_round_trip_multiple_lengths(self):
        rng = random.Random(8)
        for k in (1, 2, 3, 8):
            for text in ('', 'Z', 'Aa 09!?\né', '[Alice]: Hello Bob\n' * 5):
                with self.subTest(k=k, text=text):
                    cipher = KRotatingCaesarCipher(k, rng)
                    keys = cipher.random_keys()
                    self.assertEqual(cipher.decrypt(cipher.encrypt(text, keys), keys), text)

    def test_nonletters_do_not_advance(self):
        self.assertEqual(KRotatingCaesarCipher(2).encrypt('A é1A\nA', (3, 5)), 'D é1F\nG')

    def test_zero_keys_identity(self):
        self.assertEqual(KRotatingCaesarCipher(3).encrypt('Hello!', (0, 0, 0)), 'Hello!')

    def test_random_keys(self):
        cipher = KRotatingCaesarCipher(3, random.Random(9))
        previous = None
        for _ in range(100):
            keys = cipher.random_keys(previous)
            self.assertEqual(len(keys), 3)
            self.assertTrue(all(1 <= key <= 25 for key in keys))
            self.assertNotEqual(keys, previous)
            previous = keys

    def test_seed_reproducibility(self):
        self.assertEqual(KRotatingCaesarCipher(3, random.Random(1)).random_keys(),
                         KRotatingCaesarCipher(3, random.Random(1)).random_keys())

    def test_invalid_k(self):
        for k in (0, -1, True, 1.5, '2', None):
            with self.subTest(k=k), self.assertRaises(ValueError):
                KRotatingCaesarCipher(k)

    def test_invalid_keys(self):
        cipher = KRotatingCaesarCipher(2)
        for keys in (None, (), (1,), (1, 2, 3), (True, 2), (-1, 2), (26, 2), (1.5, 2)):
            with self.subTest(keys=keys), self.assertRaises(ValueError):
                cipher.encrypt('Hello', keys)

    def test_previous_key_from_other_k_is_ignored(self):
        # An old k=1 conversation hands over a single shift (int or 1-tuple).
        cipher = KRotatingCaesarCipher(5, random.Random(4))
        for previous in (7, (7,), (1, 2), 'junk'):
            with self.subTest(previous=previous):
                keys = cipher.random_shift(previous)
                self.assertEqual(len(keys), 5)
                self.assertTrue(all(1 <= key <= 25 for key in keys))

    def test_invalid_text(self):
        with self.assertRaises(TypeError):
            KRotatingCaesarCipher().decrypt(None, (3,))


if __name__ == '__main__':
    unittest.main()
