USAO Enigma Messenger - Group Project 3 development
Juan Forero / Steve Nguimsop Tatsiguia
Publication review date: December 7, 2026
Group filename convention: Tatsiguia-Forero (confirmed by Steve and Juan).

STATUS AND PROTECTION
Development branch: project3-development, based on 9fc550d.
Original tracked application, tests, README.md, dictionary and PDFs remain unchanged.
This branch contains Juan's additions; Steve owns production MessengerApp integration.
Remote inspection on December 7 found main at a7adfcf and project3-steve at c4f27b0.
Neither is merged into this development branch. Steve must reconcile the newer
ConversationManager/GitRepositoryManager changes when integrating. No UEMR
conversations were accessed. Benchmark backups remain local and are not published.

ALGORITHM
For zero-based ASCII-letter position i and k keys, use
    shift = (i // k + 1) * keys[i % k]
Encryption adds this shift modulo 26; decryption subtracts it.
For (3,5), the shifts are 3,5,6,10,9,15,...
For (3,5,2), they are 3,5,2,6,10,4,...
For one key, the ciphertext matches the previous RCC exactly.
Upper/lower case is preserved. Digits, punctuation, whitespace, newlines and
non-ASCII letters remain unchanged and do not consume a key position.
Keys must be integers in 0..25; bools are rejected. Zero is accepted for
decryption/interoperability; random generation selects each key in 1..25.
Repeated components are allowed. The entire previous tuple is excluded on save.
Production randomness uses SystemRandom; benchmark randomness uses seed 4163.

MODULES AND INTEGRATION
KRotatingCaesarCipher.py: generalized cipher, validation and random keys.
KCipherBreaker.py: exhaustive unknown-key recovery with a known k.
Project3Messenger.py: composes the unchanged MessengerApp and ConversationManager
with the new cipher/breaker. No duplicated username or message-format logic.
Its local-only CLI uses a no-op Git adapter and refuses directories inside a Git
checkout. Saved files retain the original conversation filename/text conventions.
No k or key is stored in a conversation file. Both readers must explicitly use
the same k. Do not mix legacy or different-k messages in the same scratch folder.
The old MessengerApp.py remains the Project 2 production entry point (k=1).
Steve will integrate k=5 into MessengerApp and decide recovery/interoperability.
Interfaces: cipher.encrypt/decrypt(text, keys) accept a length-k tuple/list;
cipher.random_shift(previous_tuple) returns a tuple. KCipherBreaker.crack(text,
speakers) returns (keys_tuple, plaintext); ConversationManager.last_shift then
stores that tuple. create_messenger(repo_path, k, git, timeout=30.0, **kwargs)
provides opt-in composition. The CLI has no timeout flag; programmatic callers
can choose timeout=1800.0. The default 30 seconds is insufficient for k=5.
Steve's KRCCBreaker returns a BreakResult, not the two-item tuple expected by
ConversationManager; adapting that interface is Steve's pending integration work.

RUNNING (Python 3.10+ and Git; standard library only)
From this interpreter repository:
    python -B run_local_tests.py
This runs all tests; real Git operations are confined to temporary directories,
global Git configuration/hooks/templates are isolated, and only file transport
is allowed. On restricted Windows sandboxes Git's shell may need permission
to run outside the sandbox. Do not bypass the isolation when granting it.

Local-only interactive demonstration, outside every Git checkout:
    python -B Project3Messenger.py "$env:TEMP/enigma-p3-demo" --k 2
Enter synthetic usernames/messages. It saves encrypted local files only.
The inherited 'nothing was pushed' output is expected. Use the same --k on every
run in that folder. The default recovery limit is 30 seconds, and a timeout
leaves existing files untouched. High-k exhaustive reading may exceed this limit.

The existing production command is python -B MessengerApp.py [UEMR-path].
WARNING: that original entry point commits and pushes real messages and retains
its existing automatic conflict reset behavior. It was not run for this work.

BENCHMARK METHODOLOGY AND REPRODUCTION
Completed command (do not rerun merely to read the saved results):
    python -B benchmark_krcc.py --max-k 5 --trials 3 --budget 1800 --seed 4163 --output benchmark_results.json
To reproduce without overwriting the verified record, use --output benchmark_repeat.json.
A complete repeat took about 23 minutes on this machine; allow more time elsewhere.

The same three synthetic two-speaker conversations are used for each k, with
lengths 121, 113 and 116 characters. Each k uses three distinct random key tuples
from Random(4163). Every trial starts a new breaker; no recovered keys or answers
are carried into subsequent searches. Trials are serial, not parallel.
Known inputs to recovery: ciphertext, k and speaker names Alice/Bob.
Unknown inputs: keys and plaintext. Ground truth is checked only after recovery.
Every search examines all 26**k tuples in lexicographic order, decrypts each
candidate, and ranks it with the existing format/dictionary/frequency scorer.
Keys generated for encryption are nonzero (1..25); search includes zero (0..25)
for compatibility. Repeated components in key tuples are permitted.
Timing uses time.perf_counter around crack() only. Setup, encryption, correctness
checks and output writes are outside the timed interval. No delays were added.
Reported recovery time is completion of exhaustive ranking, not time to first
encounter the correct key using an oracle. All completed trials below succeeded.

HARDWARE AND CONDITIONS
CPU: Intel Core i7-12650H, 10 physical cores, 16 logical processors.
OS: Windows 11 build 26300. Runtime: bundled CPython 3.12.14.
Dictionary: 437 unique words; SHA256 is recorded in benchmark_results.json.
Single process, serial execution. No other agent-run tests or computationally
intensive tasks overlapped this final benchmark. Regression tests ran afterward.
Unrelated OS activity, power state and thermal conditions were not controlled.
Each trial had an 1800-second limit; none timed out in the final run.
The JSON records full-precision times, candidate counts, original/recovered
plaintext, ciphertext, keys, source hashes, hardware and UTC start/finish times.

VERIFIED SELECTION
Minimum k with average successful exhaustive recovery time >180 seconds: k=5.
Average at k=5: 450.116146 seconds (approximately 7 minutes 30 seconds).
Assignment double-time limit: 900.232292 seconds (2 x the unrounded average).
All three k=5 recoveries were exact; each examined 11,881,376 candidates.
All k=1,2,3,4 groups used the same message set and conditions and their averages
are below 180 seconds. This establishes the empirical minimum for this
implementation, machine and tested message set. It is not a universal minimum
for the cipher or a claim about the fastest possible attack.
The longer run finished and checkpointed all 15 trials during the previous
session. On December 5, the saved records were validated without repeating any
successful search: all source/dictionary hashes matched, candidate counts were
complete, stored recovered plaintext matched, direct decryption with recovered
keys matched each original, and every average was independently recalculated.
benchmark_results.json was left byte-for-byte unchanged during this validation.
The earlier 20-second exploratory run is preserved separately under
benchmark_archive/exploratory_2026-12-04/ and is not mixed into these averages.
That archive also preserves all nine original Project 3 files and their hashes.

ACTUAL MEASURED RESULTS
Times below are seconds; three independent key/message trials per k.
k=1: [0.001160900, 0.001120400, 0.001067000]; mean=0.001116100
  keys: [[17], [23], [6]]
  candidates per trial: 26; exact recoveries: 3/3
k=2: [0.028028400, 0.026880700, 0.025487800]; mean=0.026798967
  keys: [[14, 10], [21, 11], [14, 11]]
  candidates per trial: 676; exact recoveries: 3/3
k=3: [0.708940800, 0.673663400, 0.805207300]; mean=0.729270500
  keys: [[3, 2, 8], [12, 6, 6], [2, 10, 5]]
  candidates per trial: 17576; exact recoveries: 3/3
k=4: [19.663055300, 16.687145200, 17.380170800]; mean=17.910123767
  keys: [[14, 3, 16, 19], [1, 1, 11, 1], [17, 10, 16, 22]]
  candidates per trial: 456976; exact recoveries: 3/3
k=5: [465.164393700, 439.326844500, 445.857200000]; mean=450.116146067
  keys: [[12, 6, 4, 3, 20], [19, 12, 5, 23, 7], [4, 13, 9, 25, 2]]
  candidates per trial: 11881376; exact recoveries: 3/3
Measurement interval: 2026-12-04 21:45:10 to 2026-12-04 22:08:37 CST (America/Chicago).

LIMITATIONS
Three trials are an empirical sample, not a population-level proof. Messages
are short synthetic English conversations with known speaker names. Different
lengths, languages, dictionaries, hardware and implementations can change times
and correctness. Short or ambiguous ciphertext may not have a unique answer.
This simple exhaustive algorithm is not optimal cryptanalysis; independent
streams and known prefixes may permit faster attacks. No security guarantee.
The messenger's default 30-second recovery limit is below measured k=5 recovery
time. This experiment does NOT change production defaults or public messaging.
Agree on practical reading limits and format negotiation before deploying k=5.

TESTING
Before implementation: 93 tests passed in 11.472 seconds.
Initial implementation regression: 112 tests passed in 12.096 seconds.
Pre-publication regression on December 7: 112 passed in 8.971 seconds;
zero failures, errors or skips. Full output: regression_results.txt.
The isolated runner uses only disposable local Git fixtures and fake messenger
operations; the test suite does not publish messages or touch project Git history.
19 new methods cover professor examples; all 26 legacy shifts; multi-k round
trips; nonletters/Unicode; empty messages; random keys; invalid k/keys/text;
unknown-key recovery for k=1,2,3; timeout behavior; no overwrite on timeout;
two-user messenger integration with fake Git; and local CLI path protection.
Existing username, filename, message-format and Git tests pass unchanged.

UML REVIEW AND PENDING WORK
GroupProject1 PDF: historical master-list design, not the current architecture.
v1 PDF: matches the six Project 2 classes, file-existence checks and brute-force
recovery. Minor existing differences include words being frozenset rather than
set and last_shift being optional. Keep both historical PDFs intact.
For Project 3, update the diagrams to add KRotatingCaesarCipher (k, key tuple),
KCipherBreaker (known k, timeout, candidate count), and the composition factory.
Show the existing ConversationManager using either cipher/breaker pair and
last_shift containing a tuple for the new pair. Add a timeout/error use case.
Updating the actual UML PDFs is a pending group documentation task.

REMAINING WORK AND RESPONSIBILITIES
Juan: k-RCC, exhaustive recovery, 19 new tests, verified benchmarks and branch
publication; final UML and comparison documentation follow in the next commit.
Steve: KRCCBreaker.py and 26 tests verified in project3-steve; application
integration with k=5 and recovery/interoperability decisions remain his work.
The 180-second threshold is established for our exhaustive implementation only.
Compare Steve's column attack before treating k=5 as the professor's final best k.
Use <conversation>-SOLVED-Tatsiguia-Forero.txt or
<conversation>-UNSOLVED-Tatsiguia-Forero.txt for the pending authorized group task.
No SOLVED/UNSOLVED files were published and no classmates' messages were examined.
Review this branch independently. Do not merge it automatically over newer main
or Steve's branch. Prioritize preserving his conversation/Git safety changes.
