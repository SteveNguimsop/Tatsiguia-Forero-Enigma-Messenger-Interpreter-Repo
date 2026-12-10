"""Breaks k-Rotating Caesar Cipher (k-RCC) messages without knowing k or the key.

k-RCC with key (s1, ..., sk): the i-th letter (counting from 1) is shifted
m * s_j places, where j = (i-1) mod k and m = (i-1) // k + 1.
Example from the assignment, key (3, 5, 2): shifts 3, 5, 2, 6, 10, 4, 9, ...

Why it is weak: the letters in column j (every k-th letter) are all shifted by
multiples of the same s_j, so each column is an ordinary rotating cipher with
only 26 possible shifts. Instead of trying all 26^k keys (exhaustive brute
force, which takes minutes for k = 5), we:

1. guess k = 1, 2, ..., max_k,
2. for each column pick the shift whose letters look most like English
   (chi-squared letter frequencies),
3. polish the key one column at a time, keeping any change that makes the
   whole text look more like a real conversation ("Name: message" lines
   whose names match the filename, and real English words),
4. keep the best result over all k (a smaller k wins ties).

That is roughly 26 * k tries per column guess, so any k breaks in seconds.

Command line:
    python KRCCBreaker.py path/to/Some-File.txt [more files...]
"""

import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from CipherBreaker import DEFAULT_WORDS_PATH, ENGLISH_LETTER_FREQ, CipherBreaker

ALPHABET_SIZE = 26
WORD_PATTERN = re.compile(r"[A-Za-z]+")
# "[Steve]: hi" (our format) or "Steve: hi" (other groups' format)
LEADING_NAME = re.compile(r"^\s*\[?([A-Za-z][A-Za-z0-9]*)\]?\s*:")


@dataclass
class BreakResult:
    k: int
    key: tuple[int, ...]
    plaintext: str
    seconds: float
    word_ratio: float     # fraction of words found in the English word list
    format_ratio: float   # fraction of lines that start with a speaker's name

    @property
    def looks_solved(self) -> bool:
        return self.word_ratio >= 0.5 or self.format_ratio >= 0.75


class KRCCBreaker:
    def __init__(self, words_path: str | Path = DEFAULT_WORDS_PATH, max_k: int = 12):
        self.words = CipherBreaker.load_words(words_path)
        self.max_k = max_k

    # ---------- k-RCC math ----------
    @staticmethod
    def apply_key(text: str, key: tuple[int, ...] | list[int], direction: int) -> str:
        """Encrypt (direction=1) or decrypt (direction=-1) text with a k-RCC key."""
        k = len(key)
        out, i = [], 0
        for ch in text:
            if ch.isascii() and ch.isalpha():
                base = ord("A") if ch.isupper() else ord("a")
                shift = (i // k + 1) * key[i % k]
                out.append(chr(base + (ord(ch) - base + direction * shift) % ALPHABET_SIZE))
                i += 1
            else:
                out.append(ch)
        return "".join(out)

    @classmethod
    def encrypt(cls, text: str, key) -> str:
        return cls.apply_key(text, key, 1)

    @classmethod
    def decrypt(cls, text: str, key) -> str:
        return cls.apply_key(text, key, -1)

    # ---------- filenames ----------
    @staticmethod
    def speakers_from_filename(filename: str) -> tuple[str, ...]:
        """'Cc-Leigha.txt', '[Cc]-[Leigha].txt' -> ('Cc', 'Leigha')."""
        stem = Path(filename).name
        stem = stem[:-4] if stem.lower().endswith(".txt") else stem
        stem = re.split(r"-(?:UN)?SOLVED-", stem, maxsplit=1)[0]
        return tuple(part.strip("[] ") for part in stem.split("-") if part.strip("[] "))

    @staticmethod
    def solved_filename(filename: str, group: str, solved: bool = True) -> str:
        """'Cc-Leigha.txt' -> 'Cc-Leigha-SOLVED-<group>.txt'."""
        path = Path(filename)
        tag = "SOLVED" if solved else "UNSOLVED"
        return f"{path.stem}-{tag}-{group}{path.suffix or '.txt'}"

    # ---------- scoring ----------
    @staticmethod
    def format_ratio(text: str, speakers: tuple[str, ...] = ()) -> float:
        lines = [line for line in text.splitlines() if line.strip()]
        if not lines:
            return 0.0
        allowed = {s.lower() for s in speakers}
        hits = 0
        for line in lines:
            match = LEADING_NAME.match(line)
            if match and (not allowed or match.group(1).lower() in allowed):
                hits += 1
        return hits / len(lines)

    def word_ratio(self, text: str) -> float:
        words = [w.lower() for w in WORD_PATTERN.findall(text)]
        if not words:
            return 0.0
        return sum(w in self.words for w in words) / len(words)

    @staticmethod
    def chi_squared(letters: list[str]) -> float:
        counts = [0] * ALPHABET_SIZE
        for c in letters:
            counts[ord(c) - ord("a")] += 1
        total = sum(counts)
        if total == 0:
            return 0.0
        return sum((obs - total * p / 100) ** 2 / (total * p / 100)
                   for obs, p in zip(counts, ENGLISH_LETTER_FREQ))

    def score(self, text: str, speakers: tuple[str, ...] = ()) -> tuple[float, float]:
        letters = [c.lower() for c in text if c.isascii() and c.isalpha()]
        return (self.format_ratio(text, speakers) + self.word_ratio(text),
                -self.chi_squared(letters))

    # ---------- attack ----------
    def column_guess(self, letters: list[str], k: int) -> list[int]:
        """Best shift for each column on letter frequencies alone."""
        key = []
        for j in range(k):
            column = [(i, c) for i, c in enumerate(letters) if i % k == j]
            key.append(min(range(ALPHABET_SIZE), key=lambda s: self.chi_squared(
                [chr(ord("a") + (ord(c) - ord("a") - (i // k + 1) * s) % ALPHABET_SIZE)
                 for i, c in column])))
        return key

    def polish(self, ciphertext: str, key: list[int], speakers: tuple[str, ...]):
        """Change one column at a time while the whole text keeps improving."""
        best = self.score(self.decrypt(ciphertext, key), speakers)
        improved = True
        while improved:
            improved = False
            for j in range(len(key)):
                for shift in range(ALPHABET_SIZE):
                    if shift == key[j]:
                        continue
                    trial = key[:j] + [shift] + key[j + 1:]
                    score = self.score(self.decrypt(ciphertext, trial), speakers)
                    if score > best:
                        key, best, improved = trial, score, True
        return key, best

    def crack(self, ciphertext: str, speakers: tuple[str, ...] = ()) -> BreakResult:
        start = time.perf_counter()
        letters = [c.lower() for c in ciphertext if c.isascii() and c.isalpha()]
        # Need a few letters per column, or a large k just memorizes noise.
        max_k = max(1, min(self.max_k, len(letters) // 4))

        best_key, best_score = [0], None
        for k in range(1, max_k + 1):
            key, score = self.polish(ciphertext, self.column_guess(letters, k), speakers)
            if best_score is None or score > best_score:  # strict: smaller k wins ties
                best_key, best_score = key, score

        plaintext = self.decrypt(ciphertext, best_key)
        return BreakResult(
            k=len(best_key), key=tuple(best_key), plaintext=plaintext,
            seconds=time.perf_counter() - start,
            word_ratio=self.word_ratio(plaintext),
            format_ratio=self.format_ratio(plaintext, speakers),
        )

    def crack_file(self, path: str | Path) -> BreakResult:
        path = Path(path)
        with open(path, encoding="utf-8", newline="") as file:
            ciphertext = file.read().replace("\r\n", "\n")
        return self.crack(ciphertext, self.speakers_from_filename(path.name))


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[-1].strip())
        return 1
    breaker = KRCCBreaker()
    for name in argv[1:]:
        result = breaker.crack_file(name)
        verdict = "looks SOLVED" if result.looks_solved else "probably NOT solved"
        print(f"===== {Path(name).name}: k={result.k} key={result.key} "
              f"in {result.seconds:.1f}s ({verdict}; words {result.word_ratio:.0%}, "
              f"name lines {result.format_ratio:.0%})")
        print(result.plaintext.rstrip("\n"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
