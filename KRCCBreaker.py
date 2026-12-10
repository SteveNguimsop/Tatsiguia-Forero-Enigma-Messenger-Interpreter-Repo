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

With --write, a result file is saved next to each input, for the
"break each other's messages" part of Group Project 3:
    Cc-Leigha-SOLVED-Tatsiguia-Forero.txt    decrypted conversation, or
    Cc-Leigha-UNSOLVED-Tatsiguia-Forero.txt  best attempt, if it did not look
                                             solved within TIME_LIMIT_SECONDS
Pushing those files to UEMR is done by hand with git.

Command line:
    python KRCCBreaker.py [--write] path/to/Some-File.txt [more files...]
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

GROUP = "Tatsiguia-Forero"
# Twice our own k = 5 exhaustive break time (450.116146 s, README-Tatsiguia-Forero.txt).
TIME_LIMIT_SECONDS = 2 * 450.116146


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
    def __init__(self, words_path: str | Path = DEFAULT_WORDS_PATH, max_k: int = 12,
                 preferred_k: tuple[int, ...] = ()):
        """preferred_k: values of k to try first (the messenger uses (5, 1)).

        If one of them gives a confident result (every line starts with one of
        the filename's speakers and most words are English), the search stops
        there instead of trying every k up to max_k.
        """
        self.words = CipherBreaker.load_words(words_path)
        self.max_k = max_k
        self.preferred_k = tuple(preferred_k)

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

    def word_ratio(self, text: str, speakers: tuple[str, ...] = ()) -> float:
        """Fraction of words that are English or one of the speakers' names."""
        words = [w.lower() for w in WORD_PATTERN.findall(text)]
        if not words:
            return 0.0
        names = {s.lower() for s in speakers}
        return sum(w in self.words or w in names for w in words) / len(words)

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
        return (self.format_ratio(text, speakers) + self.word_ratio(text, speakers),
                -self.chi_squared(letters))

    # ---------- attack ----------
    @staticmethod
    def name_fits(name: str, cipher_name: str) -> bool:
        """Could cipher_name be name encrypted? Same length, digits in the same places."""
        return len(name) == len(cipher_name) and all(
            (a.isdigit() and a == b) or (a.isalpha() and b.isalpha())
            for a, b in zip(name, cipher_name))

    @staticmethod
    def name_constraints(name: str, cipher_name: str, start: int, k: int) -> dict[int, set[int]]:
        """Shifts allowed in each column if cipher_name is name encrypted.

        The name letter at letter index i means m * s_j = (cipher - plain)
        mod 26, with column j = i % k and m = i // k + 1.
        """
        allowed: dict[int, set[int]] = {}
        pos = start
        for plain, cipher in zip(name.lower(), cipher_name.lower()):
            if not plain.isalpha():
                continue
            j, m = pos % k, pos // k + 1
            diff = (ord(cipher) - ord(plain)) % ALPHABET_SIZE
            shifts = {s for s in range(ALPHABET_SIZE) if (m * s - diff) % ALPHABET_SIZE == 0}
            allowed[j] = allowed.get(j, shifts) & shifts
            pos += 1
        return allowed

    def name_lines(self, ciphertext: str, speakers: tuple[str, ...]):
        """(first letter index, cipher name, speakers that fit) for each line."""
        index = 0
        for line in ciphertext.split("\n"):
            match = LEADING_NAME.match(line)
            if match:
                fits = [s for s in speakers if self.name_fits(s, match.group(1))]
                if fits:
                    start = index + sum(c.isascii() and c.isalpha() for c in line[:match.start(1)])
                    yield start, match.group(1), fits
            index += sum(c.isascii() and c.isalpha() for c in line)

    def crib_guesses(self, ciphertext: str, letters: list[str], k: int,
                     speakers: tuple[str, ...]) -> list[list[int]]:
        """Starting keys from known plaintext: each line starts with a speaker's name.

        Encryption leaves brackets, colons and newlines alone, so the position
        and length of every line's name are visible. We try each speaker for
        the first line; on later lines we keep the speakers that agree with
        what is already known. A contradiction means this k is wrong, so that
        start is dropped.
        """
        lines = list(self.name_lines(ciphertext, speakers))
        if not lines:
            return []
        guess = self.column_guess(letters, k)
        starts = []
        first_start, first_cipher, first_fits = lines[0]
        for first_name in first_fits:
            options = [set(range(ALPHABET_SIZE)) for _ in range(k)]
            consistent = True
            for number, (start, cipher_name, fits) in enumerate(lines):
                names = [first_name] if number == 0 else fits
                agreeing = []
                for name in names:
                    allowed = self.name_constraints(name, cipher_name, start, k)
                    if all(options[j] & shifts for j, shifts in allowed.items()):
                        agreeing.append(allowed)
                if not agreeing:
                    consistent = False
                    break
                for j in set().union(*agreeing):
                    union = set().union(*(a[j] for a in agreeing if j in a))
                    if all(j in a for a in agreeing):
                        options[j] &= union
            if consistent:
                starts.append([guess[j] if guess[j] in options[j] else min(options[j])
                               for j in range(k)])
        return starts

    def candidate_keys(self, ciphertext: str, letters: list[str], k: int,
                       speakers: tuple[str, ...]):
        """Polish each starting key (frequency guess, name cribs); return the best."""
        starts = [self.column_guess(letters, k)]
        if speakers:
            starts += [crib for crib in self.crib_guesses(ciphertext, letters, k, speakers)
                       if crib not in starts]
        return max((self.polish(ciphertext, start, speakers) for start in starts),
                   key=lambda found: found[1])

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

        def result(key):
            plaintext = self.decrypt(ciphertext, key)
            return BreakResult(
                k=len(key), key=tuple(key), plaintext=plaintext,
                seconds=time.perf_counter() - start,
                word_ratio=self.word_ratio(plaintext, speakers),
                format_ratio=self.format_ratio(plaintext, speakers),
            )

        # Fast path: our own files use known k values, and the speaker names
        # from the filename make a correct guess easy to recognize. The names
        # also pin down the key, so even a one-word message can be read: these
        # k values are not limited by the letters-per-column rule above.
        tried = set()
        if speakers:
            for k in self.preferred_k:
                if 1 <= k <= min(self.max_k, len(letters)) and k not in tried:
                    tried.add(k)
                    key, _ = self.candidate_keys(ciphertext, letters, k, speakers)
                    guess = result(key)
                    if guess.format_ratio == 1.0 and guess.word_ratio >= 0.5:
                        return guess

        best_key, best_score = [0], None
        for k in range(1, max_k + 1):
            key, score = self.candidate_keys(ciphertext, letters, k, speakers)
            if best_score is None or score > best_score:  # strict: smaller k wins ties
                best_key, best_score = key, score
        return result(best_key)

    def recover(self, ciphertext: str, speakers: tuple[str, ...] = ()):
        """(key, plaintext): the interface ConversationManager expects.

        A k = 1 key is returned as a plain int, like the Project 2 breaker.
        """
        found = self.crack(ciphertext, speakers)
        return (found.key[0] if found.k == 1 else found.key), found.plaintext

    def crack_file(self, path: str | Path) -> BreakResult:
        path = Path(path)
        with open(path, encoding="utf-8", newline="") as file:
            ciphertext = file.read().replace("\r\n", "\n")
        return self.crack(ciphertext, self.speakers_from_filename(path.name))

    @staticmethod
    def is_result_file(filename: str) -> bool:
        return re.search(r"-(?:UN)?SOLVED-", Path(filename).name) is not None

    def write_result(self, path: str | Path, result: BreakResult, group: str = GROUP) -> Path:
        """Save the SOLVED (or UNSOLVED) file next to the encrypted file."""
        path = Path(path)
        solved = result.looks_solved and result.seconds <= TIME_LIMIT_SECONDS
        out = path.with_name(self.solved_filename(path.name, group, solved))
        with open(out, "w", encoding="utf-8", newline="\n") as file:
            file.write(result.plaintext)
        return out


def main(argv: list[str]) -> int:
    args = argv[1:]
    write = "--write" in args
    files = [a for a in args if a != "--write"]
    if not files:
        print(__doc__.strip().splitlines()[-1].strip())
        return 1
    breaker = KRCCBreaker()
    for name in files:
        if KRCCBreaker.is_result_file(name):
            print(f"===== {Path(name).name}: skipped (already a SOLVED/UNSOLVED result file)")
            continue
        result = breaker.crack_file(name)
        verdict = "looks SOLVED" if result.looks_solved else "probably NOT solved"
        print(f"===== {Path(name).name}: k={result.k} key={result.key} "
              f"in {result.seconds:.1f}s ({verdict}; words {result.word_ratio:.0%}, "
              f"name lines {result.format_ratio:.0%})")
        print(result.plaintext.rstrip("\n"))
        if write:
            print(f"----- wrote {breaker.write_result(name, result).name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
