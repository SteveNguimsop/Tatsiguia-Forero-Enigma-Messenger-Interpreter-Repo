USAO Enigma Messenger - Software Engineering Group Project 3
Steve Nguimsop Tatsiguia / Juan Forero
README-Tatsiguia-Forero.txt | Review: December 7, 2026

1. PURPOSE AND BRANCH STATUS
Extend the Project 2 messenger with k-Rotating Caesar Cipher (k-RCC), measure
unknown-key recovery, and compare recovery methods. This is educational
cryptography, not a secure messaging system.

Juan's branch: project3-development, based on Project 2 commit 9fc550d.
Implementation publication commit: 0c8c9d58f53e77ded0d84fbfce16cb1bb1b8582b.
Remote main inspected at a7adfcf93e67140b0dace1b58a14cec41f8f4d9b.
Steve's branch inspected at c4f27b05ccae9c57f8fb9f69319a9f01e99cef48.
No merge/rebase was performed. Original production source, Project 2 tests,
README.md, dictionary, and the two original UML PDFs are unchanged on this branch.
No UEMR conversations were accessed or published during this work.

2. ORIGINAL ROTATING CAESAR CIPHER
For letter number n (starting at 1), RCC uses shift n*s modulo 26.
RotatingCaesarCipher.encrypt(text, shift) adds it; decrypt subtracts it.
CipherBreaker tries all 26 shifts, ranking format, dictionary words, then letter
frequency. The random shift is not stored in the conversation file.

3. GENERALIZED k-RCC
With k keys and zero-based ASCII-letter index i:
    shift = (i // k + 1) * keys[i % k]
Encrypt by adding the shift modulo 26; decrypt by subtracting it.
The index runs through the entire conversation, including speaker names, and
is not restarted at each line. Case is preserved. Digits, punctuation, spaces,
newlines and non-ASCII characters are unchanged and do not advance the index.
k=1 matches the previous cipher for every shift 0..25.

4. PROFESSOR'S EXAMPLES
2-RCC keys (3,5): shifts 3,5,6,10,9,15,...; AAAAAA -> DFGKJP.
3-RCC keys (3,5,2): shifts 3,5,2,6,10,4,...; AAAAAA -> DFCGKE.
These examples and legacy compatibility are asserted by unit tests.

5. RANDOM KEYS AND INPUT VALIDATION
KRotatingCaesarCipher(k=1, rng=None) requires a positive integer k (not bool).
validate_keys accepts exactly k integers from 0 through 25, rejecting bools.
random_keys uses SystemRandom by default; each component is in 1..25. Repeated
components are allowed. The previous complete tuple is excluded when supplied.
Zero keys are accepted for interoperability and included in recovery searches.
An injected seeded random.Random is used for reproducible experiments only.

6. EXHAUSTIVE RECOVERY
KCipherBreaker(k=1, timeout=30.0).crack(ciphertext, speakers=()) returns
(keys_tuple, plaintext). k and speaker names are known; keys and plaintext are
not. Every tuple in product(range(26), repeat=k) is decrypted and ranked with
Project 2 CipherBreaker.score: lexicographic (format fraction, dictionary word
fraction, negative chi-squared English letter-frequency distance). Ties keep
the first key tuple. candidates_tried records evaluated candidates.
The full 26**k search completes even if the true key occurs earlier: no plaintext
oracle or artificial delay is used. A deadline raises TimeoutError instead of
returning a partial guess. Empty/nonletter-only text returns unchanged with
zero keys and no search. Ranking is heuristic, not proof of correct plaintext.

7. HARDWARE AND SOFTWARE
Intel Core i7-12650H; 10 physical cores; 16 logical processors.
Windows 11 build 26300; CPython 3.12.14. Application code uses the standard library.
Dictionary: 437 unique words. Source/dictionary SHA256 hashes and full hardware
metadata are recorded in benchmark_results.json. Hashes describe original local
bytes; Windows Git checkout line-ending conversion may change a byte hash without
changing code. Compare LF-normalized text if reviewing a fresh CRLF checkout.

8. EXPERIMENTAL CONDITIONS
Three independent random key tuples per k, seed 4163, using the same three
synthetic Alice/Bob conversations (121, 113, 116 characters) for k=1 through 5.
Each trial constructs a fresh breaker. Keys and expected plaintext are used only
for encryption and post-recovery validation, never as inputs to crack().
Serial, single-process execution; no concurrent agent tests or heavy work.
Unrelated OS load, power state and temperature were not controlled.
time.perf_counter measures crack() only, excluding setup/encryption/validation.
1800-second limit per trial; none timed out. Measurement interval:
December 4, 2026, 21:45:10-22:08:37 CST (December 5, 03:45:10-04:08:37 UTC).
All 15 completed results were preserved and revalidated; no exhaustive rerun was
needed. The exploratory 20-second run and nine original files remain in the
local benchmark_archive/exploratory_2026-12-04 backup, excluded from publication.

9. ALL 15 EXHAUSTIVE MEASUREMENTS
Seconds, three trials per k:
k=1: [0.001160900, 0.001120400, 0.001067000]; mean=0.001116100
  26 candidates/trial; exact recovery 3/3
k=2: [0.028028400, 0.026880700, 0.025487800]; mean=0.026798967
  676 candidates/trial; exact recovery 3/3
k=3: [0.708940800, 0.673663400, 0.805207300]; mean=0.729270500
  17,576 candidates/trial; exact recovery 3/3
k=4: [19.663055300, 16.687145200, 17.380170800]; mean=17.910123767
  456,976 candidates/trial; exact recovery 3/3
k=5: [465.164393700, 439.326844500, 445.857200000]; mean=450.116146067
  11,881,376 candidates/trial; exact recovery 3/3
All 15 recovered the exact original plaintext. Full-precision values, keys,
ciphertext, recovered plaintext, counts and correctness are in benchmark_results.json.
Each k=5 exhaustive trial examined 11,881,376 candidates.

10. SELECTED k AND DOUBLE-TIME LIMIT
Minimum measured k with average successful exhaustive recovery >180 s: k=5.
Average: 450.116146 seconds, approximately 7 minutes and 30 seconds.
Double-time limit: 900.232292 seconds, computed as twice the unrounded average.
k=1..4 averages are below 180 seconds under the same experimental conditions.
This minimum applies to THIS exhaustive implementation, hardware, scorer and
synthetic message set. It is not a universal security threshold or the best
attacker's time. Section 15 supplies contradictory evidence for a broader claim.
The professor/Steve must clarify whether the assignment measures this exhaustive
algorithm or the fastest available successful recovery method. No different k
has been established for the column attack. Do not silently increase k or claim
k=5 resists all attacks for 180 seconds.

11. TEST RESULTS
Original Project 2 baseline: 93 passed in 11.472 s.
Initial Project 3 regression: 112 passed in 12.096 s.
Post-benchmark regression: 112 passed in 14.090 s (December 5).
Pre-publication regression: 112 passed in 8.971 s (December 7).
Final regression: 112 passed in 11.464 s (December 7), no failures/errors/skips.
Full final regression output is in regression_results.txt.
19 added methods cover 1/2/3-RCC, all legacy shifts, larger-k round trips,
Unicode/nonletters, empty/invalid inputs, random key generation, synthetic
recovery, timeout/no overwrite, fake-Git messaging, and local CLI path protection.
Existing username/filename validation, formatting, conversation and Git tests
remain intact. Real Git tests are confined to disposable local repositories.
Steve's 26 test methods passed separately in 8.415 s from an unmodified temporary
snapshot of c4f27b0. These are not merged into this branch's 112-test suite.
Combined separate executions: 138 passing methods, not an integrated 138-test run.

12. RUN COMMANDS
Python 3.10+ and Git, from the interpreter repository root:
    python -B run_local_tests.py
The runner isolates global Git config/hooks/templates and restricts Git to
file transport and temporary repositories. Do not bypass these safeguards.

Local-only demonstration (PowerShell), using synthetic data outside Git checkouts:
    python -B Project3Messenger.py "$env:TEMP/enigma-p3-demo" --k 2
This composes the existing MessengerApp with a no-op Git adapter. It saves only
scratch files, refuses folders in Git checkouts, and does not publish messages.
Use the same k for subsequent reads. The inherited 'nothing was pushed' output
is expected. The CLI has no timeout option; k=5 reads can exceed its 30-second
limit. This experimental entry point does not replace Steve's production work.

Production Project 2 command (reference only, NOT run in this task):
    python -B MessengerApp.py [path-to-UEMR-clone]
It sends real messages and can reset local work during conflict recovery.
Coordinate with Steve before using it; this branch does not enable k=5 there.

Reproduction command (new output; do not repeat just to inspect saved evidence):
    python -B benchmark_krcc.py --max-k 5 --trials 3 --budget 1800 --seed 4163 --output benchmark_repeat.json
A complete run took about 23 minutes here. The default budget of 20 s is only
exploratory; timeouts are not successful recoveries. Use a NEW output file.

Limited comparison (requires the locally fetched c4f27b0 object):
    python -B compare_recovery_methods.py --output column_comparison_repeat.json
It reads fixed Git blobs into a temporary folder, runs Steve's 26 synthetic tests,
and recovers our three saved k=5 ciphertexts. No fetch, checkout, UEMR access or
exhaustive search. Existing output is protected from accidental overwrite.

13. STEVE'S COLUMN ATTACK: VERIFIED CODE
Source: project3-steve at c4f27b05ccae9c57f8fb9f69319a9f01e99cef48,
KRCCBreaker.py and test_KRCCBreaker.py. Not copied/merged into this branch.
KRCCBreaker(words_path=DEFAULT_WORDS_PATH, max_k=12) tries candidate k values
1..max(1, min(max_k, number_of_ASCII_letters // 4)). For a proposed k it splits
letter positions into k columns. Each column uses one rotating key, so it tries
26 shifts per column and initially selects by chi-squared letter frequencies.
polish() changes one column key at a time, accepting strictly improving whole
conversation scores: (format_ratio + word_ratio, negative chi-squared).
It continues until no single-column change improves the score, then compares
candidate k values. Smaller k wins equal scores. Both '[Name]:' and 'Name:'
formats are recognized. Filenames can supply expected speaker names.

crack() returns a BreakResult with k, key, plaintext, seconds, word_ratio and
format_ratio. looks_solved is true at word_ratio >= 0.5 OR format_ratio >= 0.75;
it is a heuristic confidence flag, not exact-match validation. crack_file() reads
UTF-8 and normalizes CRLF. The CLI prints results; solved_filename() only builds
a name, and does not write or publish a SOLVED file.

14. EXHAUSTIVE SEARCH VERSUS COLUMN RECOVERY
Exhaustive search evaluates 26**k full key combinations with known k. Column
initialization evaluates 26 shifts for each of k independent streams, then
performs variable numbers of full-text polishing passes and searches several
candidate k values. It avoids complete Cartesian enumeration, but polishing
may stop at a local optimum; short columns/noisy language can mislead scoring.
The source's statement 'any k breaks in seconds' is broader than the evidence:
default search is bounded at 12 and by text length, there is no recovery timeout,
and neither runtime nor success is guaranteed for arbitrary messages or k.
Input/key validation is also less strict than KRotatingCaesarCipher's API.

15. VERIFIED LOCAL COMPARISON AND REPORTED CLASS RESULTS
Steve reports currently tested class messages were k=1 and solved in under four
seconds. This report was supplied by the user; those messages were not inspected
or rerun in this task. Do not describe that claim as independently measured here.

Verified comparison: Steve's unmodified default breaker, unknown k, same three
saved k=5 ciphertexts, dictionary and computer, known Alice/Bob speaker names.
Trials ran serially after his tests, measured around crack with perf_counter.
They ran on a different date from the exhaustive benchmark; OS load/power were
not controlled, so this is a limited comparison rather than a rigorous speedup
study. Ground truth was checked after each recovery; all keys and plaintexts matched.
Trial 1: 0.213487600 s; recovered k=5; exact key and plaintext.
Trial 2: 0.254108800 s; recovered k=5; exact key and plaintext.
Trial 3: 0.252969400 s; recovered k=5; exact key and plaintext.
Average: 0.240188600 seconds. All three are below 180 seconds.
Evidence: column_comparison_results.json records the snapshot/source hashes,
benchmark hash, test output, individual times, inferred k/keys and recovered text.
This establishes that these k=5 examples are readily recoverable with this attack.
It does not erase the exhaustive measurements or establish a secure larger k.

16. LEIGHA'S "you have been HACKED" MESSAGE: EVIDENCE LIMIT
The phrase/topic was supplied in the user's summary of Steve's email. In the
inspected Steve snapshot, Leigha appears only in filename parsing/naming examples
such as Cc-Leigha.txt and Cc-Leigha-SOLVED-Tatsiguia-Forero.txt. No supporting
ciphertext, recovered plaintext, key, timing or authenticated outcome was found
in its code, tests or README. The tests explicitly use synthetic conversations.
Therefore this README records the reported topic without claiming an independent
recovery, sender verification or a compromise of the messenger. Steve should
supply approved evidence before a fuller assignment account is finalized.
No additional classmates' messages were accessed or attacked.

17. UML DELIVERABLES AND ARCHITECTURE
UML/Enigma_Messenger_UML_Diagrams_Project3.pdf contains four readable diagrams:
use-case model, existing class model, k-RCC/column class model, and local message
sequence including recovery timeout. UML/build_project3_uml.py is the editable
source. It uses ReportLab only to render documentation; the app has no new runtime
dependency. A scoped .gitattributes rule prevents Git line-ending conversion of
the generated PDF. From the repository root, with ReportLab installed:
    python -B UML/build_project3_uml.py
Both historical PDFs are preserved unchanged. Project 1's master-list design is
historical; Project 2 removed MasterListManager and added CipherBreaker. New UML
uses the existing blue rounded-box style, with clearly labeled branch boundaries.
It does not imply that Steve's tool is wired into the production application.

18. INTEGRATION HANDOFF AND OVERLAP
Steve owns production integration, k=5 configuration and practical reading rules.
Juan provides modular components and local composition without editing MessengerApp.
KRotatingCaesarCipher.encrypt/decrypt(text, keys) accepts a tuple/list of length k.
random_shift(previous_tuple) is a compatibility alias returning new random keys.
KCipherBreaker.crack(text, speakers) returns (keys_tuple, plaintext).
ConversationManager can receive these dependencies; last_shift becomes a tuple
at runtime, although its old annotations still say int. The production defaults
remain the original one-key classes.
create_messenger(repo_path, k, git, timeout=30.0, **kwargs) supplies this composition.
30 s is insufficient for exhaustive k=5 (mean 450.116146 s); programmatic callers
can choose timeout=1800.0, but deployment should consider the faster attack.
Steve's BreakResult is NOT the two-item return expected by ConversationManager;
he must adapt the interface and decide k/key state and timeout behavior.
Files store neither k nor keys. Legacy/mixed-k interoperability needs an explicit
policy. Username/filename rules remain case-insensitive with preserved spelling;
message format is '[user]: text\n' and messages are collapsed to one line.

Remote main has changes absent from this branch: case-insensitive conversation
file lookup and speaker spelling; GitAccessError preserving denied pushes; and
additional tests. Git conflict recovery still includes reset --hard, including
a newer pull-conflict path that discards unsent work. Do not assume those changes
remove destructive recovery risk. Preserve/review them during Steve's integration.
No merge, main edit or Steve-branch edit was performed here. Tests on this branch
are not a validation of the eventual merged application.

19. LIMITATIONS AND REMAINING ASSIGNMENT TASKS
Three trials per k are a small sample, not a population proof. Scoring favors
short English conversations with recognizable speakers and dictionary words.
Different text/hardware/scorers can change success and time; ambiguous messages
or keys may not have a unique recovery. No cryptographic security claim is made.

Pending for Steve/group:
- Integrate both tools and k=5 into production; settle API, mixed-k compatibility,
  recovery timeouts and safe Git conflict handling; run integrated regression.
- Clarify with the professor whether 'best k' refers to exhaustive search or the
  fastest demonstrated attack, given successful 0.24 s k=5 column recovery.
- Complete an authorized between-computer k-RCC test after integration.
- Supply evidence for Leigha's reported message before claiming its recovery.
- Complete the approved other-groups exercise and required result files. Use
  <conversation>-SOLVED-Tatsiguia-Forero.txt or
  <conversation>-UNSOLVED-Tatsiguia-Forero.txt. No such outputs were published
  here; their submission remains unverified/pending.
- Review/approve branch integration; this task does not merge or push main.

20. INDIVIDUAL CONTRIBUTIONS AND REVIEW
Juan Forero: Project 2 dictionary, validation tests and contribution notes;
Project 3 generalized cipher, exhaustive breaker, local composition, 19 tests,
isolated regression runner, 15 verified measurements, reproducible comparison,
this README, updated UML and publication of project3-development.
Steve Nguimsop Tatsiguia: existing Project 2 implementation (see repository history),
newer conversation/Git changes, and KRCCBreaker plus 26 synthetic tests verified
at c4f27b0. Production k=5 integration remains his assigned next step, not a
completed claim in this document. Reported class-message outcomes remain attributed.

Review the two Project 3 commits, benchmark/column JSON evidence and UML. Source
hashes and the preserved local archive support review without repeated expensive
experiments. No credentials, cache, virtual environment, backup archive or real
conversation file belongs in these commits. This branch is ready for Steve's
review, not automatically approved for merge or live message publication.
