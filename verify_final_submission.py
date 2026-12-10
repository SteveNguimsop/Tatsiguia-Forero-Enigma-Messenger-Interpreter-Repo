"""Minimal synthetic end-to-end audit; Git is local-only and resets are blocked.

Run from the interpreter root. Does not fetch, access UEMR, or repeat benchmarks.
Output records verification evidence, not a claim of between-computer delivery.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import tempfile
from unittest import mock

from ConversationManager import ConversationManager
from GitRepositoryManager import GitRepositoryManager
from KRotatingCaesarCipher import KRotatingCaesarCipher
from KRCCBreaker import KRCCBreaker
from MessengerApp import MessengerApp
from RotatingCaesarCipher import RotatingCaesarCipher
from test_KRCCBreaker import TestMessengerInterface


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('submission_verification.json'))
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Choose a new output path to preserve prior verification evidence.')
    project = Path(__file__).resolve().parent
    benchmark = json.loads((project / 'benchmark_results.json').read_text())
    comparison = json.loads((project / 'column_comparison_results.json').read_text())
    for group in benchmark['results']:
        assert len(group['trials']) == 3
        assert statistics.mean(t['seconds'] for t in group['trials']) == group['average_recovery_seconds']
        for trial in group['trials']:
            assert trial['status'] == 'complete' and trial['correct']
            assert trial['candidates'] == 26 ** group['k']
            assert KRotatingCaesarCipher(group['k']).decrypt(trial['ciphertext'], trial['recovered_keys']) == trial['plaintext'] == trial['recovered_plaintext']
    assert statistics.mean(t['seconds'] for t in comparison['trials']) == comparison['average_seconds']

    # Existing authorized long fixture, with punctuation and spaces intact.
    fixture = TestMessengerInterface.LONG
    keys = (3, 8, 13, 21, 2)
    encrypted = KRotatingCaesarCipher(5).encrypt(fixture, keys)
    positions = [i for i, ch in enumerate(fixture) if ch.isascii() and ch.isalpha()]
    windows = []
    for first in (126, 256, 386):
        indexes = positions[first-1:first+4]
        assert len(indexes) == 5 and all(encrypted[i] == fixture[i] for i in indexes)
        windows.append(dict(ascii_letter_positions=[first, first+4],
                            raw_character_positions=[i+1 for i in indexes],
                            unchanged_letters=''.join(fixture[i] for i in indexes)))

    short_cases = []
    for first, second in [('Amy', 'Bob'), ('A', 'B'), ('Alice', 'Steve'), ('Al', 'Bo')]:
        original = f'[{first}]: hi\n[{second}]: yo\n'
        result = KRCCBreaker(preferred_k=(5, 1)).crack(
            KRotatingCaesarCipher(5).encrypt(original, keys), (first, second))
        short_cases.append(dict(original=original, recovered=result.plaintext,
                                correct=result.plaintext == original,
                                format_ratio=result.format_ratio, looks_solved=result.looks_solved,
                                names_correct=[line.split(':')[0] for line in original.splitlines()] ==
                                [line.split(':')[0] for line in result.plaintext.splitlines()]))

    real_run = subprocess.run
    with tempfile.TemporaryDirectory(prefix='enigma_submission_') as temporary:
        root = Path(temporary).resolve()
        empty = root / 'empty'
        empty.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_ALLOW_PROTOCOL='file', GIT_TERMINAL_PROMPT='0',
                   GIT_CONFIG_COUNT='3', GIT_CONFIG_KEY_0='core.hooksPath',
                   GIT_CONFIG_VALUE_0=str(empty), GIT_CONFIG_KEY_1='init.templateDir',
                   GIT_CONFIG_VALUE_1=str(empty), GIT_CONFIG_KEY_2='commit.gpgSign',
                   GIT_CONFIG_VALUE_2='false', GIT_AUTHOR_NAME='Synthetic test',
                   GIT_AUTHOR_EMAIL='test@example.com', GIT_COMMITTER_NAME='Synthetic test',
                   GIT_COMMITTER_EMAIL='test@example.com')

        def guarded(command, **kwargs):
            if command[0] != 'git' or kwargs.get('shell'):
                raise RuntimeError('Only explicit Git commands are permitted.')
            cwd = Path(kwargs['cwd']).resolve()
            if not cwd.is_relative_to(root) or any(x in command for x in ('reset', 'clean', 'rebase')):
                raise RuntimeError('Outside/disallowed Git operation blocked.')
            if command[1] == 'clone' and not Path(command[2]).resolve().is_relative_to(root):
                raise RuntimeError('Only temporary clone sources are permitted.')
            return real_run(command, **kwargs)

        def git(folder, *arguments):
            return subprocess.run(['git', *arguments], cwd=folder, check=True,
                                  capture_output=True, text=True).stdout

        def run_app(folder, answers):
            answers = iter(answers)
            output = []
            app = MessengerApp(folder, input_func=lambda prompt: next(answers), output_func=output.append)
            app.run()
            assert any('sent and pushed' in text for text in output)
            assert app.conversations.cipher.k == 5
            assert isinstance(app.conversations.breaker, KRCCBreaker)
            return app, output

        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(subprocess, 'run', side_effect=guarded):
            remote = root / 'remote.git'
            git(root, 'init', '--bare', '--initial-branch=main', str(remote))
            for name in ('alice', 'bob', 'reader'):
                git(root, 'clone', str(remote), name)
            alice, bob, reader = (root / name for name in ('alice', 'bob', 'reader'))
            message = 'Hello Bob, are we meeting after class tomorrow? Bring the project notes and the homework to school.'
            first, output = run_app(alice, ['9invalid', 'Alice', 'ALICE', 'Bob', message])
            assert any('must start' in text for text in output) and any('cannot message yourself' in text for text in output)
            initial_keys = first.conversations.last_shift
            assert len(initial_keys) == 5
            assert first.conversations.current_filename == 'Alice-Bob.txt'
            plaintext = f'[Alice]: {message}\n'
            on_remote = git(remote, 'show', 'main:Alice-Bob.txt')
            assert on_remote != plaintext and KRotatingCaesarCipher(5).decrypt(on_remote, initial_keys) == plaintext
            reply = 'Yes, we can study together after school on friday.'
            second, _ = run_app(bob, ['bob', 'alice', reply])
            plaintext += f'[Bob]: {reply}\n'
            assert second.conversations.last_shift != initial_keys
            GitRepositoryManager(reader).pull()
            assert ConversationManager(reader).open_conversation('Alice', 'Bob') == plaintext
            assert git(remote, 'ls-tree', '--name-only', 'main').splitlines() == ['Alice-Bob.txt']

            # Same synthetic legacy fixture as TestProject3Defaults, not a real message.
            legacy = '[Juan]: Hey Steve, my part of the work is done.\n[Steve]: Hey Juan, I can read your message.\n'
            GitRepositoryManager(alice).pull()
            (alice / 'Juan-Steve.txt').write_bytes(RotatingCaesarCipher().encrypt(legacy, 7).encode())
            GitRepositoryManager(alice).commit_and_push(['Juan-Steve.txt'], 'Synthetic legacy fixture')
            assert ConversationManager(alice).open_conversation('Juan', 'Steve') == legacy
            upgrade, _ = run_app(bob, ['Steve', 'Juan', 'We now use five keys'])
            assert len(upgrade.conversations.last_shift) == 5
            GitRepositoryManager(reader).pull()
            assert ConversationManager(reader).open_conversation('Juan', 'Steve') == legacy + '[Steve]: We now use five keys\n'

            # An actual recovery exception must not write or push a changed file.
            path = reader / 'Alice-Bob.txt'
            before = path.read_bytes()
            failing = ConversationManager(reader)
            with mock.patch.object(failing.breaker, 'recover', side_effect=ValueError('Synthetic recovery failure')):
                try:
                    failing.open_conversation('Alice', 'Bob')
                except ValueError:
                    pass
                else:
                    raise AssertionError('Recovery exception was not propagated')
            assert path.read_bytes() == before
            assert git(reader, 'status', '--porcelain') == ''
            assert git(bob, 'status', '--porcelain') == ''
            commit_count = int(git(remote, 'rev-list', '--count', 'main'))

    report = dict(
        verified_utc=datetime.now(timezone.utc).isoformat(), integrated_base='824bd7b283a09c4a932df7ec6c4081cc1f5ba209',
        benchmark_sha256=hashlib.sha256((project/'benchmark_results.json').read_bytes()).hexdigest(),
        comparison_sha256=hashlib.sha256((project/'column_comparison_results.json').read_bytes()).hexdigest(),
        benchmark_trials_verified=15, exhaustive_average_k5=benchmark['results'][-1]['average_recovery_seconds'],
        double_time_seconds=2*benchmark['results'][-1]['average_recovery_seconds'],
        historical_column_average=comparison['average_seconds'],
        end_to_end=dict(passed=True, temporary_local_commits=commit_count,
                       checks=['invalid username and self-recipient rejected', 'alphabetical filename',
                               'new k=5 conversation pushed to local bare repo', 'second clone reads and appends',
                               'fresh reader recovers exact plaintext', 'new key tuple differs',
                               'legacy k=1 read and k=5 upgrade', 'recovery exception leaves ciphertext intact'],
                       git_resets_executed=0, network_operations=0,
                       temporary_repositories_removed=not root.exists()),
        periodic_weakness=dict(fixture='test_KRCCBreaker.TestMessengerInterface.LONG', windows=windows,
                               reported_we_now_example_verified=False),
        short_message_cases=short_cases,
        caveats=['No guarantee of correct plaintext or speaker order for every short ciphertext.',
                 'Production recover() has no timeout or mandatory confidence-rejection check.',
                 'Git conflict reset paths were not executed.', 'No between-computer or UEMR message test.'])
    args.output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
