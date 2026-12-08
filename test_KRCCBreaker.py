import random
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import KRCCBreaker as breaker_module
from KRCCBreaker import BreakResult, KRCCBreaker

# Synthetic conversations only: no real messages from the class repo.
BRACKETS = (
    "[Amy]: Hey Bob, are we still meeting at the library after class today? I need help with the "
    "chemistry homework before the exam on Friday.\n"
    "[Bob]: Yes, I will be there around three. Bring your notes and the textbook so we can study "
    "chapter five together.\n"
    "[Amy]: Thanks! I will also bring the slides from the lecture.\n"
)
NO_BRACKETS = (
    "Amy: Hey Bob, are we still meeting at the library after class today? I need help with the "
    "chemistry homework before the exam on Friday.\n"
    "Bob: Yes, I will be there around three. Bring your notes and the textbook so we can study.\n"
)
SHORT = "[Amy]: are we still meeting at the library after class today\n[Bob]: yes see you there\n"


class TestKRCCMath(unittest.TestCase):
    def test_assignment_example_3_5_2(self):
        # Shifts 3, 5, 2, 6, 10, 4 applied to "AAAAAA".
        self.assertEqual(KRCCBreaker.encrypt("AAAAAA", (3, 5, 2)), "DFCGKE")

    def test_assignment_example_3_5(self):
        # Shifts 3, 5, 6, 10.
        self.assertEqual(KRCCBreaker.encrypt("aaaa", (3, 5)), "dfgk")

    def test_k1_matches_original_rcc(self):
        self.assertEqual(KRCCBreaker.encrypt("Hello", (2,)), "Jirty")

    def test_non_letters_unchanged_and_do_not_advance(self):
        self.assertEqual(KRCCBreaker.encrypt("A-A A!", (1, 2)), "B-C C!")

    def test_round_trip(self):
        rng = random.Random(1)
        for k in range(1, 9):
            key = [rng.randint(0, 25) for _ in range(k)]
            with self.subTest(key=key):
                self.assertEqual(KRCCBreaker.decrypt(KRCCBreaker.encrypt(BRACKETS, key), key), BRACKETS)


class TestFilenames(unittest.TestCase):
    def test_speakers(self):
        cases = {
            "Cc-Leigha.txt": ("Cc", "Leigha"),
            "[Cc]-[Leigha].txt": ("Cc", "Leigha"),
            "charmaine-lydia.txt": ("charmaine", "lydia"),
            "Juan-Steve-SOLVED-Tatsiguia-Forero.txt": ("Juan", "Steve"),
            "Amy-Bob-UNSOLVED-Tatsiguia-Forero.txt": ("Amy", "Bob"),
            "some/folder/Amy-Bob.txt": ("Amy", "Bob"),
        }
        for filename, expected in cases.items():
            with self.subTest(filename=filename):
                self.assertEqual(KRCCBreaker.speakers_from_filename(filename), expected)

    def test_solved_filename(self):
        self.assertEqual(KRCCBreaker.solved_filename("Cc-Leigha.txt", "Tatsiguia-Forero"),
                         "Cc-Leigha-SOLVED-Tatsiguia-Forero.txt")
        self.assertEqual(KRCCBreaker.solved_filename("Cc-Leigha.txt", "Tatsiguia-Forero", solved=False),
                         "Cc-Leigha-UNSOLVED-Tatsiguia-Forero.txt")


class TestScoring(unittest.TestCase):
    def setUp(self):
        self.breaker = KRCCBreaker()

    def test_format_ratio_both_styles(self):
        self.assertEqual(self.breaker.format_ratio("[Amy]: hi\nBob: yo\n", ("Amy", "Bob")), 1.0)

    def test_format_ratio_wrong_names(self):
        self.assertEqual(self.breaker.format_ratio("[Eve]: hi\n", ("Amy", "Bob")), 0.0)

    def test_format_ratio_any_name_without_speakers(self):
        self.assertEqual(self.breaker.format_ratio("Eve: hi\nplain line\n"), 0.5)

    def test_format_ratio_empty(self):
        self.assertEqual(self.breaker.format_ratio(""), 0.0)

    def test_word_ratio(self):
        self.assertEqual(self.breaker.word_ratio("hello xqzv"), 0.5)
        self.assertEqual(self.breaker.word_ratio("123"), 0.0)

    def test_chi_squared(self):
        self.assertEqual(self.breaker.chi_squared([]), 0.0)
        english = self.breaker.chi_squared(list("thequickbrownfoxjumpsoverthelazydog"))
        noise = self.breaker.chi_squared(list("qzxjqzxjqzxjvvkk"))
        self.assertLess(english, noise)


class TestCrack(unittest.TestCase):
    """k is never given to the breaker."""

    def setUp(self):
        self.breaker = KRCCBreaker()
        self.rng = random.Random(2026)

    def assertCracks(self, plaintext, speakers, ks):
        for k in ks:
            key = tuple(self.rng.randint(1, 25) for _ in range(k))
            with self.subTest(k=k, key=key):
                result = self.breaker.crack(KRCCBreaker.encrypt(plaintext, key), speakers)
                self.assertEqual(result.plaintext, plaintext)
                self.assertTrue(result.looks_solved)

    def test_bracket_format_k1_to_8(self):
        self.assertCracks(BRACKETS, ("Amy", "Bob"), range(1, 9))

    def test_other_groups_format(self):
        self.assertCracks(NO_BRACKETS, ("Amy", "Bob"), [1, 5])

    def test_short_message(self):
        self.assertCracks(SHORT, ("Amy", "Bob"), [1, 3, 5])

    def test_without_speaker_names(self):
        self.assertCracks(BRACKETS, (), [5])

    def test_finds_the_right_k(self):
        key = (4, 17, 9, 22, 11)
        result = self.breaker.crack(KRCCBreaker.encrypt(BRACKETS, key), ("Amy", "Bob"))
        self.assertEqual(result.k, 5)
        self.assertEqual(result.key, key)

    def test_k5_is_fast(self):
        result = self.breaker.crack(KRCCBreaker.encrypt(BRACKETS, (3, 8, 13, 21, 2)), ("Amy", "Bob"))
        self.assertLess(result.seconds, 60)  # exhaustive brute force takes minutes

    def test_gibberish_is_not_marked_solved(self):
        result = self.breaker.crack("Xq zvb qqkj wxzv mmrt plkq zzxv", ("Amy", "Bob"))
        self.assertFalse(result.looks_solved)

    def test_no_letters(self):
        result = self.breaker.crack("123 !?\n")
        self.assertEqual((result.k, result.plaintext), (1, "123 !?\n"))

    def test_max_k_limits_search(self):
        breaker = KRCCBreaker(max_k=2)
        result = breaker.crack(KRCCBreaker.encrypt(BRACKETS, (3, 8, 13, 21, 2)), ("Amy", "Bob"))
        self.assertLessEqual(result.k, 2)
        self.assertNotEqual(result.plaintext, BRACKETS)


class TestFilesAndCommandLine(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self._tmp.name)
        self.file = self.folder / "Amy-Bob.txt"
        # Windows line endings must not matter.
        self.file.write_bytes(KRCCBreaker.encrypt(BRACKETS, (6, 1, 20)).replace("\n", "\r\n").encode())

    def tearDown(self):
        self._tmp.cleanup()

    def test_crack_file_uses_names_from_filename(self):
        result = KRCCBreaker().crack_file(self.file)
        self.assertEqual(result.plaintext, BRACKETS)
        self.assertEqual(result.format_ratio, 1.0)

    def test_main_prints_result(self):
        with mock.patch("builtins.print") as fake_print:
            self.assertEqual(breaker_module.main(["KRCCBreaker.py", str(self.file)]), 0)
        printed = "\n".join(str(call.args[0]) for call in fake_print.call_args_list)
        self.assertIn("k=3", printed)
        self.assertIn("looks SOLVED", printed)
        self.assertIn("[Amy]: Hey Bob", printed)

    def test_main_without_arguments_shows_usage(self):
        with mock.patch("builtins.print") as fake_print:
            self.assertEqual(breaker_module.main(["KRCCBreaker.py"]), 1)
        self.assertIn("python KRCCBreaker.py", fake_print.call_args[0][0])

    def test_break_result_thresholds(self):
        self.assertTrue(BreakResult(1, (1,), "", 0, 0.5, 0).looks_solved)
        self.assertTrue(BreakResult(1, (1,), "", 0, 0, 0.75).looks_solved)
        self.assertFalse(BreakResult(1, (1,), "", 0, 0.4, 0.5).looks_solved)


if __name__ == "__main__":
    unittest.main()
