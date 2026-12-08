"""Exhaustive key search with the Project 2 English/format scorer."""

from itertools import product
import math
from time import perf_counter

from CipherBreaker import CipherBreaker
from KRotatingCaesarCipher import KRotatingCaesarCipher


class KCipherBreaker:
    def __init__(self, k=1, timeout=30.0):
        self.cipher = KRotatingCaesarCipher(k)
        if timeout is not None and (not math.isfinite(timeout) or timeout <= 0):
            raise ValueError("timeout must be positive and finite, or None.")
        self.timeout = timeout
        self.scorer = CipherBreaker()
        self.candidates_tried = 0

    def crack(self, ciphertext, speakers=()):
        """Return highest-ranked (keys, text); timeout never returns a partial guess.

        k is known, keys are not. Search includes zero keys for interoperability.
        Ties select the lexicographically first tuple. Scores are heuristics,
        not authentication or a guarantee of correct recovery.
        """
        if not isinstance(ciphertext, str):
            raise TypeError("ciphertext must be a string.")
        start = perf_counter()
        self.candidates_tried = 0
        if not any(ch.isascii() and ch.isalpha() for ch in ciphertext):
            return (0,) * self.cipher.k, ciphertext
        best = None
        for keys in product(range(26), repeat=self.cipher.k):
            if self.timeout is not None and perf_counter() - start >= self.timeout:
                raise TimeoutError("Key search exceeded its time budget.")
            text = self.cipher.decrypt(ciphertext, keys)
            score = self.scorer.score(text, speakers)
            self.candidates_tried += 1
            if best is None or score > best[0]:
                best = score, keys, text
        return best[1], best[2]
