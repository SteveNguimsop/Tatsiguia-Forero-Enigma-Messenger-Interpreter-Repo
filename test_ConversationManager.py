import random
import tempfile
import unittest
from pathlib import Path

from ConversationManager import DEFAULT_K, ConversationManager
from KRCCBreaker import KRCCBreaker
from KRotatingCaesarCipher import KRotatingCaesarCipher
from RotatingCaesarCipher import RotatingCaesarCipher


class TestProject3Defaults(unittest.TestCase):
    """With no cipher given, conversations are saved with k-RCC, k = 5."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_best_k_is_5(self):
        self.assertEqual(DEFAULT_K, 5)
        manager = ConversationManager(self.repo)
        self.assertIsInstance(manager.cipher, KRotatingCaesarCipher)
        self.assertEqual(manager.cipher.k, 5)
        self.assertIsInstance(manager.breaker, KRCCBreaker)

    def test_saved_file_uses_five_keys(self):
        manager = ConversationManager(self.repo)
        manager.open_conversation("Alice", "Bob")
        text = manager.append_message("Alice", "Hello Bob, are we meeting after class today?")
        keys = manager.save_conversation(manager.current_filename, text)
        self.assertEqual(len(keys), 5)
        on_disk = (self.repo / "Alice-Bob.txt").read_bytes().decode("utf-8")
        self.assertNotIn("Hello", on_disk)
        self.assertEqual(KRotatingCaesarCipher(5).decrypt(on_disk, keys), text)

    def test_reopen_recovers_keys_and_new_keys_differ(self):
        first = ConversationManager(self.repo)
        first.open_conversation("Alice", "Bob")
        keys = first.save_conversation(first.current_filename,
                                       first.append_message("Alice", "Hello Bob, see you in class tomorrow"))
        second = ConversationManager(self.repo)
        self.assertEqual(second.open_conversation("Bob", "Alice"),
                         "[Alice]: Hello Bob, see you in class tomorrow\n")
        self.assertEqual(second.last_shift, keys)
        new_keys = second.save_conversation(second.current_filename,
                                            second.append_message("Bob", "Yes, see you there"))
        self.assertNotEqual(new_keys, keys)

    def test_old_k1_conversation_is_upgraded_to_k5(self):
        # Like our real Juan-Steve.txt: saved by Project 2 with a single shift.
        old = "[Juan]: Hey Steve, my part of the work is done.\n[Steve]: Hey Juan, I can read your message.\n"
        (self.repo / "Juan-Steve.txt").write_bytes(RotatingCaesarCipher().encrypt(old, 7).encode())

        manager = ConversationManager(self.repo)
        self.assertEqual(manager.open_conversation("Steve", "Juan"), old)
        self.assertEqual(manager.last_shift, 7)
        text = manager.append_message("Steve", "We now use five keys")
        keys = manager.save_conversation(manager.current_filename, text)  # used to raise ValueError
        self.assertEqual(len(keys), 5)
        self.assertEqual(ConversationManager(self.repo).open_conversation("Juan", "Steve"), text)

    def test_custom_breaker_is_kept(self):
        breaker = KRCCBreaker()
        self.assertIs(ConversationManager(self.repo, breaker=breaker).breaker, breaker)


class ConversationTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        self.cipher = RotatingCaesarCipher(random.Random(42))
        self.manager = ConversationManager(self.repo, cipher=self.cipher)

    def tearDown(self):
        self._tmp.cleanup()

    def write_encrypted(self, filename, text, shift):
        (self.repo / filename).write_bytes(self.cipher.encrypt(text, shift).encode("utf-8"))


class TestExists(ConversationTestCase):
    def test_missing_file(self):
        self.assertFalse(self.manager.exists("Alice-Bob.txt"))

    def test_existing_file(self):
        (self.repo / "Alice-Bob.txt").write_text("")
        self.assertTrue(self.manager.exists("Alice-Bob.txt"))

    def test_rejects_paths_outside_repo(self):
        with self.assertRaises(ValueError):
            self.manager.exists("../Alice-Bob.txt")


class TestOpenConversation(ConversationTestCase):
    def test_new_conversation_creates_empty_file(self):
        text = self.manager.open_conversation("Bob", "Alice")
        self.assertEqual(text, "")
        self.assertEqual(self.manager.current_filename, "Alice-Bob.txt")
        self.assertEqual((self.repo / "Alice-Bob.txt").read_text(), "")
        self.assertIsNone(self.manager.last_shift)

    def test_existing_conversation_is_decrypted(self):
        plain = "[Alice]: Did you get my message?\n[Bob]: Yes I did\n"
        self.write_encrypted("Alice-Bob.txt", plain, 11)
        self.assertEqual(self.manager.open_conversation("Alice", "Bob"), plain)
        self.assertEqual(self.manager.last_shift, 11)

    def test_windows_line_endings_are_normalized(self):
        plain = "[Alice]: hi\n[Bob]: hello\n"
        encrypted = self.cipher.encrypt(plain, 4).replace("\n", "\r\n")
        (self.repo / "Alice-Bob.txt").write_bytes(encrypted.encode("utf-8"))
        self.assertEqual(self.manager.open_conversation("Alice", "Bob"), plain)

    def test_invalid_users_raise(self):
        with self.assertRaises(ValueError):
            self.manager.open_conversation("Alice", "B-o-b")
        self.assertEqual(list(self.repo.iterdir()), [])

    def test_creates_repo_folder_if_missing(self):
        manager = ConversationManager(self.repo / "sub", cipher=self.cipher)
        manager.open_conversation("Alice", "Bob")
        self.assertTrue((self.repo / "sub" / "Alice-Bob.txt").is_file())


class TestCaseInsensitiveUsernames(ConversationTestCase):
    """'juan' and 'Juan' must open the same conversation file (bug found in live test)."""

    def setUp(self):
        super().setUp()
        self.plain = "[Juan]: Hey Steve\n[Steve]: Hey Juan\n"
        self.write_encrypted("Juan-Steve.txt", self.plain, 11)

    def test_lowercase_names_open_existing_file(self):
        for a, b in [("juan", "steve"), ("STEVE", "juan"), ("Steve", "juan"), ("Juan", "Steve")]:
            with self.subTest(a=a, b=b):
                self.assertEqual(self.manager.open_conversation(a, b), self.plain)
                self.assertEqual(self.manager.current_filename, "Juan-Steve.txt")

    def test_no_duplicate_file_created(self):
        self.manager.open_conversation("juan", "steve")
        text = self.manager.append_message("steve", "still here")
        self.manager.save_conversation(self.manager.current_filename, text)
        self.assertEqual([p.name for p in self.repo.iterdir()], ["Juan-Steve.txt"])

    def test_message_uses_existing_spelling(self):
        self.manager.open_conversation("juan", "steve")
        self.assertTrue(self.manager.append_message("juan", "hi").endswith("[Juan]: hi\n"))
        self.assertTrue(self.manager.append_message("STEVE", "yo").endswith("[Steve]: yo\n"))

    def test_new_conversation_keeps_typed_spelling(self):
        self.manager.open_conversation("steve", "amy")
        self.assertEqual(self.manager.current_filename, "amy-steve.txt")
        self.assertEqual(self.manager.append_message("steve", "hi"), "[steve]: hi\n")

    def test_speaker_name_without_open_conversation(self):
        self.assertEqual(self.manager.speaker_name("juan"), "juan")

    def test_find_conversation_when_repo_folder_missing(self):
        manager = ConversationManager(self.repo / "missing")
        self.assertEqual(manager.find_conversation("juan", "Steve"), "juan-Steve.txt")


class TestMatchFilename(unittest.TestCase):
    def test_exact_match_wins(self):
        existing = ["juan-steve.txt", "Juan-Steve.txt"]
        self.assertEqual(ConversationManager.match_filename("Juan-Steve.txt", existing), "Juan-Steve.txt")

    def test_case_insensitive_match(self):
        self.assertEqual(ConversationManager.match_filename("juan-steve.txt", ["a-b.txt", "Juan-Steve.txt"]),
                         "Juan-Steve.txt")

    def test_several_case_variants_pick_first_alphabetically(self):
        existing = ["juan-steve.txt", "JUAN-STEVE.txt"]
        self.assertEqual(ConversationManager.match_filename("Juan-Steve.txt", existing), "JUAN-STEVE.txt")

    def test_no_match(self):
        self.assertIsNone(ConversationManager.match_filename("Amy-Bob.txt", ["Juan-Steve.txt"]))


class TestAppendMessage(ConversationTestCase):
    def test_first_message(self):
        self.manager.open_conversation("Alice", "Bob")
        self.assertEqual(self.manager.append_message("Alice", "Hello Bob"), "[Alice]: Hello Bob\n")

    def test_appends_to_end(self):
        self.write_encrypted("Alice-Bob.txt", "[Alice]: Hello Bob\n", 3)
        self.manager.open_conversation("Alice", "Bob")
        self.assertEqual(self.manager.append_message("Bob", "Hi Alice"),
                         "[Alice]: Hello Bob\n[Bob]: Hi Alice\n")

    def test_adds_missing_newline(self):
        self.manager.current_text = "[Alice]: no newline"
        self.assertEqual(self.manager.append_message("Bob", "ok"),
                         "[Alice]: no newline\n[Bob]: ok\n")

    def test_message_collapsed_to_one_line(self):
        self.assertEqual(self.manager.append_message("Bob", "  two\nlines  "), "[Bob]: two lines\n")

    def test_empty_message_raises(self):
        with self.assertRaises(ValueError):
            self.manager.append_message("Bob", "   ")

    def test_invalid_user_raises(self):
        with self.assertRaises(ValueError):
            self.manager.append_message("B ob", "hi")


class TestSaveConversation(ConversationTestCase):
    def test_file_is_encrypted_not_plaintext(self):
        self.manager.open_conversation("Alice", "Bob")
        text = self.manager.append_message("Alice", "secret meeting at noon")
        shift = self.manager.save_conversation("Alice-Bob.txt", text)
        on_disk = (self.repo / "Alice-Bob.txt").read_bytes().decode("utf-8")
        self.assertNotIn("secret", on_disk)
        self.assertEqual(self.cipher.decrypt(on_disk, shift), text)

    def test_uses_lf_line_endings(self):
        self.manager.open_conversation("Alice", "Bob")
        self.manager.save_conversation("Alice-Bob.txt", "[Alice]: a\n[Bob]: b\n")
        self.assertNotIn(b"\r", (self.repo / "Alice-Bob.txt").read_bytes())

    def test_new_shift_differs_from_previous(self):
        for previous in range(1, 26):
            with self.subTest(previous=previous):
                self.write_encrypted("Alice-Bob.txt", "[Alice]: Hello there Bob\n", previous)
                self.manager.open_conversation("Alice", "Bob")
                text = self.manager.append_message("Bob", "hey")
                self.assertNotEqual(self.manager.save_conversation("Alice-Bob.txt", text), previous)

    def test_full_round_trip_between_two_users(self):
        alice = ConversationManager(self.repo)
        alice.open_conversation("Alice", "Bob")
        alice.save_conversation(alice.current_filename, alice.append_message("Alice", "Hi Bob"))

        bob = ConversationManager(self.repo)
        self.assertEqual(bob.open_conversation("Bob", "Alice"), "[Alice]: Hi Bob\n")
        bob.save_conversation(bob.current_filename, bob.append_message("Bob", "Hi Alice"))

        again = ConversationManager(self.repo)
        self.assertEqual(again.open_conversation("Alice", "Bob"),
                         "[Alice]: Hi Bob\n[Bob]: Hi Alice\n")


if __name__ == "__main__":
    unittest.main()
