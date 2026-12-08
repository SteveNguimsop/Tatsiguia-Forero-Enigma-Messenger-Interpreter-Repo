"""Opt-in k-RCC wiring and local-only CLI. Does not invoke real Git."""

import argparse
from pathlib import Path

from ConversationManager import ConversationManager
from KCipherBreaker import KCipherBreaker
from KRotatingCaesarCipher import KRotatingCaesarCipher
from MessengerApp import MessengerApp


def create_messenger(repo_path, k, git, timeout=30.0, **kwargs):
    conversations = ConversationManager(
        repo_path, cipher=KRotatingCaesarCipher(k),
        breaker=KCipherBreaker(k, timeout))
    return MessengerApp(repo_path, git=git, conversations=conversations, **kwargs)


class LocalOnlyRepository:
    def pull(self):
        return False

    def commit_and_push(self, files, message="Update conversation"):
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--k', type=int, default=1)
    args = parser.parse_args()
    folder = args.folder.resolve()
    # Never use this experimental CLI in a Git checkout, including UEMR.
    if any((p / '.git').exists() for p in (folder, *folder.parents)):
        parser.error('Use a scratch folder outside all Git repositories.')
    print('LOCAL ONLY: encrypted files are saved; nothing is committed or pushed.')
    try:
        create_messenger(folder, args.k, LocalOnlyRepository()).run()
    except (ValueError, TimeoutError, OSError) as error:
        parser.exit(1, str(error) + '\n')


if __name__ == '__main__':
    main()
