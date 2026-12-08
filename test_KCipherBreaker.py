import tempfile
import unittest
from pathlib import Path
from unittest import mock

from KCipherBreaker import KCipherBreaker
from KRotatingCaesarCipher import KRotatingCaesarCipher
from Project3Messenger import create_messenger, main
from test_MessengerApp import FakeGit


class TestKRecovery(unittest.TestCase):
    def test_recovery_one_two_three_keys(self):
        text = '[Alice]: Hello Bob, are we meeting after class tomorrow?\n[Bob]: Yes, bring the homework.\n'
        for keys in ((3,), (3, 5), (3, 5, 2)):
            with self.subTest(keys=keys):
                breaker = KCipherBreaker(len(keys))
                self.assertEqual(breaker.crack(KRotatingCaesarCipher(len(keys)).encrypt(text, keys),
                                              ('Alice', 'Bob')), (keys, text))
                self.assertEqual(breaker.candidates_tried, 26 ** len(keys))

    def test_empty_and_nonletters(self):
        for text in ('', '123 !\né'):
            self.assertEqual(KCipherBreaker(2).crack(text), ((0, 0), text))

    def test_invalid_budget(self):
        for budget in (0, -1, float('inf'), float('nan')):
            with self.assertRaises(ValueError):
                KCipherBreaker(1, budget)

    def test_timeout_is_not_a_partial_success(self):
        with mock.patch('KCipherBreaker.perf_counter', side_effect=[0, 2]):
            with self.assertRaises(TimeoutError):
                KCipherBreaker(2, 1).crack('Hello')

    def test_invalid_ciphertext(self):
        with self.assertRaises(TypeError):
            KCipherBreaker().crack(None)

    def test_messenger_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            for answers in (['Alice', 'Bob', 'Hello Bob'], ['Bob', 'Alice', 'Hello Alice']):
                git = FakeGit()
                app = create_messenger(tmp, 2, git, input_func=lambda prompt, it=iter(answers): next(it),
                                       output_func=lambda text: None)
                app.run()
                self.assertEqual(git.pushed, [(['Alice-Bob.txt'], 'Update Alice-Bob.txt')])
            text = create_messenger(tmp, 2, FakeGit()).conversations.open_conversation('Alice', 'Bob')
            self.assertEqual(text, '[Alice]: Hello Bob\n[Bob]: Hello Alice\n')

    def test_timeout_does_not_overwrite_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'Alice-Bob.txt'
            path.write_text('ciphertext', encoding='utf-8')
            app = create_messenger(tmp, 2, FakeGit())
            with mock.patch.object(app.conversations.breaker, 'crack', side_effect=TimeoutError):
                with self.assertRaises(TimeoutError):
                    app.conversations.open_conversation('Alice', 'Bob')
            self.assertEqual(path.read_text(), 'ciphertext')

    def test_local_cli_refuses_git_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / '.git').mkdir()
            with mock.patch('sys.argv', ['Project3Messenger.py', tmp]), mock.patch('sys.stderr'):
                with self.assertRaises(SystemExit) as caught:
                    main()
            self.assertEqual(caught.exception.code, 2)


if __name__ == '__main__':
    unittest.main()
