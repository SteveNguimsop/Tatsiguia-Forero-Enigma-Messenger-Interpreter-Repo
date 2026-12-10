"""Run all tests with Git confined to disposable repositories and file transport."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock


def main(no_conflict_recovery=False):
    real_run = subprocess.run
    with tempfile.TemporaryDirectory(prefix='enigma_tests_') as temp:
        root = Path(temp).resolve()
        empty = root / 'empty'
        empty.mkdir()
        # Empty repository-local hooks directory for the reviewed denial fixtures.
        # No system/global templates or hooks are inherited.
        (empty / 'hooks').mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_ALLOW_PROTOCOL='file', GIT_TERMINAL_PROMPT='0',
                   GIT_CONFIG_COUNT='4', GIT_CONFIG_KEY_0='core.hooksPath',
                   GIT_CONFIG_VALUE_0='hooks', GIT_CONFIG_KEY_1='init.templateDir',
                   GIT_CONFIG_VALUE_1=str(empty), GIT_CONFIG_KEY_2='commit.gpgSign',
                   GIT_CONFIG_VALUE_2='false', GIT_CONFIG_KEY_3='core.longpaths',
                   GIT_CONFIG_VALUE_3='true')

        def guarded(args, **kwargs):
            if not isinstance(args, (list, tuple)) or args[0] != 'git':
                raise RuntimeError('Only Git subprocesses are permitted in this suite.')
            cwd = Path(kwargs['cwd']).resolve()
            if not cwd.is_relative_to(root) or kwargs.get('shell'):
                raise RuntimeError('Git must run inside the test temporary directory.')
            if no_conflict_recovery and args[1] == 'reset':
                raise RuntimeError('Git resets are disabled for this verification run.')
            if args[1] == 'clone' and not Path(args[2]).resolve().is_relative_to(root):
                raise RuntimeError('Only disposable clone sources are permitted.')
            return real_run(args, **kwargs)

        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(tempfile, 'tempdir', str(root)), \
                mock.patch.object(subprocess, 'run', side_effect=guarded):
            tests = unittest.defaultTestLoader.discover(str(Path(__file__).parent))
            if no_conflict_recovery:
                excluded = {
                    'test_GitRepositoryManager.TestCommitAndPush.test_conflict_on_same_file_raises_and_resets',
                    'test_GitRepositoryManager.TestAccessDenied.test_pull_recovers_when_unsent_message_conflicts',
                }

                def mark_skipped(suite):
                    for test in suite:
                        if isinstance(test, unittest.TestSuite):
                            mark_skipped(test)
                        elif test.id() in excluded:
                            name = test._testMethodName
                            method = getattr(type(test), name)
                            setattr(type(test), name, unittest.skip(
                                'Requested restriction: no destructive Git conflict recovery.')(method))

                mark_skipped(tests)
            result = unittest.TextTestRunner(verbosity=2).run(tests)
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-conflict-recovery', action='store_true',
                        help='Skip the two reset-based conflict tests and block Git reset.')
    raise SystemExit(main(parser.parse_args().no_conflict_recovery))
