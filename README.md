# Tatsiguia-Forero-Enigma-Messenger-Interpreter-Repo

Enigma_Messenger is an educational encrypted messenger for USAO students (CSCI-4163, Group Project 3).
Conversations are stored in the public
[USAO-Enigma-Messenger-Repo](https://github.com/qtranokc/USAO-Enigma-Messenger-Repo) (UEMR),
The integrated Project 3 application saves conversations using k-RCC with five new
random keys and reads them with the column-based `KRCCBreaker`, including legacy k=1 files.
Use the `project3-finalization` branch (or its approved integration into `project3`);
the default `main` branch does not yet contain these changes.

See [README-Tatsiguia-Forero.txt](README-Tatsiguia-Forero.txt) for the verified timings,
limitations and run instructions, and [the submission checklist](SUBMISSION-CHECKLIST-Tatsiguia-Forero.txt)
for remaining requirements. This cipher is not secure: short messages can be
misread, and periodic letter blocks have zero shift.

## Group Members

- **Steve Nguimsop Tatsiguia:** Initial messenger, column-based recovery, k=5 production integration, legacy-key fix, conversation/Git updates and integrated tests.
- **Juan Forero:** Dictionary/validation contributions, generalized k-RCC, exhaustive benchmarks, tests, final README/UML and submission verification. A coordinated Project 3 between-computer test remains unverified.

## Setup

Requires Python 3.10+ and git. Clone both repos side by side:

```
git clone https://github.com/qtranokc/USAO-Enigma-Messenger-Repo
git clone https://github.com/SteveNguimsop/Tatsiguia-Forero-Enigma-Messenger-Interpreter-Repo
```

```
Software Engineering/
├── USAO-Enigma-Messenger-Repo/          <- messages (UEMR)
└── Tatsiguia-Forero-Enigma-Messenger-Interpreter-Repo/
```

## Run

```
cd Tatsiguia-Forero-Enigma-Messenger-Interpreter-Repo
git switch project3-finalization
python MessengerApp.py
```

If UEMR is somewhere else, pass its path: `python MessengerApp.py C:\path\to\USAO-Enigma-Messenger-Repo`,
or set the `UEMR_PATH` environment variable.

What happens when you run it:

1. Pulls the latest messages from GitHub.
2. Asks for your username and who you want to message. Usernames must be letters and digits and start with a letter.
3. Builds `[User1]-[User2].txt`, with the names in alphabetical order.
4. If the file exists, it is decrypted and printed. Otherwise an empty file is created.
5. Asks for your message, appends `[you]: message` and re-encrypts the whole file with five fresh keys. Legacy files are upgraded on save.
6. Commits and pushes the file to GitHub. The commit message never contains your text.

## How decryption works without storing keys

`KRCCBreaker` tries preferred k values 5 and 1, using column frequencies, speaker-name
constraints and whole-text scoring; it falls back to a bounded search over k.
Its `recover()` adapter returns the key and plaintext to `ConversationManager`.
Recovery is heuristic, has no production deadline, and is not guaranteed for every
short message or speaker name. Git conflict recovery can discard unsent local work.

`KCipherBreaker` remains the separate exhaustive benchmark implementation. Its
measured k=5 average was 450.116146 seconds; the historical column comparison was
0.240189 seconds. The group selected k=5 under the exhaustive-search interpretation.

## Files

| File | UML class / purpose |
|---|---|
| `MessengerApp.py` | `MessengerApp`, the program entry point and prompts |
| `UserValidator.py` | `UserValidator`, the username rules and the `[User1]-[User2].txt` filename |
| `ConversationManager.py` | `ConversationManager`, which opens, decrypts, appends, encrypts and saves |
| `GitRepositoryManager.py` | `GitRepositoryManager`, which runs `pull` and `commit_and_push` with git |
| `RotatingCaesarCipher.py` | `RotatingCaesarCipher`, the RCC from Individual Project 2 |
| `CipherBreaker.py` | `CipherBreaker`, which recovers the random shift by brute force |
| `KRotatingCaesarCipher.py` | Generalized k-RCC and random key tuples; production k=5 |
| `KRCCBreaker.py` | Production column recovery, legacy compatibility and `BreakResult` |
| `KCipherBreaker.py`, `benchmark_krcc.py` | Exhaustive benchmark, separate from production reading |
| `english_words.txt` | Helper word list used by `CipherBreaker` |
| `test_*.py` | Unit test suite, one file per class |
| `UML/` | Original diagrams plus integrated Project 3 PDF and editable source |

The v1 UML drops `MasterListManager` because Group Project 2 says UEMR holds *only* message files.
A conversation exists exactly when its file exists. `CipherBreaker` was added.

## Tests

```
python -B run_local_tests.py --no-conflict-recovery
```

The runner discovers 180 tests and deliberately skips two reset-based conflict tests
under this restriction. Git uses disposable local repositories and file transport;
only reviewed local denial-fixture hooks are enabled. No UEMR/network test is run.
Steve's `KRCCBreaker.py --write` can generate local SOLVED/UNSOLVED files for explicitly
authorized inputs. Its confidence/time classification is not proof of correct recovery
or an enforced deadline; validate outputs before submission. No result files were
published in this finalization. See `finalization_regression.txt` for the final result. For synthetic end-to-end
verification, run `python -B verify_final_submission.py --output verification_repeat.json`.
