"""k interleaved rotating shifts; only ASCII letters advance the position."""

import random


class KRotatingCaesarCipher:
    def __init__(self, k=1, rng=None):
        if type(k) is not int or k < 1:
            raise ValueError("k must be a positive integer.")
        self.k = k
        self._rng = rng if rng is not None else random.SystemRandom()

    def validate_keys(self, keys):
        if not isinstance(keys, (tuple, list)) or len(keys) != self.k:
            raise ValueError("Provide exactly k integer keys.")
        if any(type(key) is not int or not 0 <= key < 26 for key in keys):
            raise ValueError("Keys must be integers from 0 through 25.")
        return tuple(keys)

    def random_keys(self, previous=None):
        """Uniform nonzero keys, excluding the previous complete tuple.

        A previous key for a different k (e.g. the single shift of an old k=1
        conversation) cannot repeat, so it is ignored instead of rejected.
        """
        if previous is not None:
            try:
                previous = self.validate_keys(previous)
            except ValueError:
                previous = None
        while True:
            keys = tuple(self._rng.randrange(1, 26) for _ in range(self.k))
            if keys != previous:
                return keys

    def random_shift(self, previous_shift=None):
        """Compatibility with ConversationManager's cipher interface."""
        return self.random_keys(previous_shift)

    def encrypt(self, text, keys):
        return self._rotate(text, keys, 1)

    def decrypt(self, text, keys):
        return self._rotate(text, keys, -1)

    def _rotate(self, text, keys, direction):
        keys = self.validate_keys(keys)
        if not isinstance(text, str):
            raise TypeError("text must be a string.")
        result = []
        position = 0
        for ch in text:
            if ch.isascii() and ch.isalpha():
                base = ord('A') if ch.isupper() else ord('a')
                shift = (position // self.k + 1) * keys[position % self.k]
                result.append(chr(base + (ord(ch) - base + direction * shift) % 26))
                position += 1
            else:
                result.append(ch)
        return ''.join(result)
