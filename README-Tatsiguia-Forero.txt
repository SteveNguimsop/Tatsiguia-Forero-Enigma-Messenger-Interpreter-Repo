USAO Enigma Messenger - Software Engineering Group Project 3
Steve Nguimsop Tatsiguia / Juan Forero
README-Tatsiguia-Forero.txt | Finalization: December 10, 2026

1. PURPOSE AND INTEGRATED BRANCH
Project 3 generalizes the Project 2 messenger to k-Rotating Caesar Cipher,
measures exhaustive unknown-key recovery, and compares a faster column attack.
This is educational cryptography, not a secure messaging system.

Steve integrated the project on project3 at
824bd7b283a09c4a932df7ec6c4081cc1f5ba209 (including the December 10 result writer).
The original review started at 0367fec; this branch was safely fast-forwarded
to include Steve's concurrent addition before final verification:
project3-finalization. It contains both earlier branches, including Juan's
0c8c9d5 implementation and 9822d90 documentation commits and Steve's c4f27b0 tool.
Remote main remains a7adfcf, project3-development 9822d90, project3-steve c4f27b0.
No remote main/project3 merge or overwrite is performed by this finalization task.
Only documentation, UML, verification evidence and a narrowly scoped test-runner
correction are changed here. Production source remains Steve's integrated code.
Both repositories are public, independently verified from GitHub metadata.
No classmates' messages were accessed, decrypted or published in this task.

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

5. RANDOM KEYS AND PREVIOUS-KEY FIX
KRotatingCaesarCipher(k=1, rng=None) requires a positive integer k (not bool).
validate_keys accepts exactly k integers in 0..25, rejecting bools. Encryption
and decryption still validate the supplied key. random_keys uses SystemRandom;
each component is 1..25. Components may repeat; a valid previous complete tuple
of the same length is excluded. random_shift is its compatibility alias.

Steve fixed random_keys so an incompatible previous key is ignored instead of
raising ValueError. This permits an old integer shift (or one-element tuple)
from k=1 recovery to be followed by a new k=5 save. The implementation catches
any ValueError from validating previous, so malformed previous values are also
ignored. It does not weaken encrypt/decrypt key validation. Existing tests cover
integer, other-length tuple and malformed previous keys; local integration also
verified the legacy-to-k=5 transition. Seeded randomness is for experiments only.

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

7. HARDWARE, SOFTWARE AND HISTORICAL SOURCE
Benchmark computer: Intel Core i7-12650H; 10 physical cores; 16 logical CPUs.
Windows 11 build 26300; CPython 3.12.14. Application code uses the standard library.
Dictionary: 437 unique words. Full hardware metadata and original source/dictionary
SHA256 hashes remain in benchmark_results.json.
The recorded measurements describe the pre-integration exhaustive implementation,
not a fresh measurement of the updated production breaker. Historical source is
available at 0c8c9d5/9822d90. KRotatingCaesarCipher.random_keys changed during
integration; the rotation equation and exhaustive search were not redesigned.
Byte hashes can also differ after LF/CRLF checkout conversion. Preserve the JSON
records and compare the corresponding historical source, not unrelated new bytes.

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

10. SELECTED k, INTERPRETATION AND DOUBLE-TIME LIMIT
Selected k=5 follows the group's December 10 interpretation of the assignment:
measure the minimum k for our exhaustive key-tuple search. Its average successful
recovery was 450.116146 seconds, approximately 7 minutes 30 seconds; k=1..4 were
below 180 seconds with comparable messages and conditions. Twice the unrounded
average is 900.232292 seconds for the group's interpreted exercise time limit.
Production is now integrated and saves whole conversations with five fresh keys.

The historical column attack recovered the same k=5 examples in 0.240189 seconds
on average. This is a significant cipher weakness. k=5 does not give a universal
three-minute security guarantee, and increasing k need not provide meaningful
resistance to column recovery. The phrase 'best k' is methodology-dependent.
We have Steve's coordination decision, not evidence of professor approval of
this interpretation. We do not claim any larger k is proven secure, or that
all messages at every possible k are always recovered in seconds.

11. INTEGRATED TEST AND VERIFICATION RESULTS
Steve reported 175 passing tests. We independently discovered the same 175.
At 0367fec, the initial restricted run on December 10: 171 passed, 2 errors, 2 skipped,
24.030 seconds. Both errors were test setup: the isolated runner's empty Git
template omitted the hooks directory required by the new denial fixtures.
The runner now provides an empty local hooks directory and permits only local
fixture hooks while keeping global/system configuration and templates isolated.
No production class or existing test assertion was changed to make tests pass.

Corrected verification: 173 passed, zero failures/errors, two deliberate skips
(out of 175 discovered), 26.110 seconds. Steve then added five result-writer tests at 824bd7b (180 total).
Final latest-source regression: 180 discovered, 178 executed/passed, zero failures
or errors, two skipped, 49.832 seconds. Full output: finalization_regression.txt;
see SUBMISSION-CHECKLIST-Tatsiguia-Forero.txt.
The two original real-conflict tests execute reset --hard and are skipped under
the user's explicit restriction. Therefore this run does NOT independently
verify a claim of every test passing. All other integrated tests execute.

verify_final_submission.py separately exercised three disposable local clones
and a local bare remote: validation, filename ordering, new k=5 save, pull/read,
append/re-encryption with changed keys, legacy k=1 read/upgrade, and unchanged
ciphertext on a raised recovery exception. Four temporary local commits were
created/pushed; no network or reset ran. All temporary repositories were removed.
Evidence: submission_verification.json. This is not between-computer delivery.

Historical logs/results remain available: Project 2 baseline 93; Juan's branch
112 passed; original Steve tool 26 passed separately. Do not add these counts
to the final total; the integrated suite already includes their overlapping tests.

12. EXECUTION AND VERIFICATION COMMANDS
Requires Python 3.10+ and Git. Run from this interpreter repository root.
Use a checkout of project3-finalization (or the branch receiving its approved
integration), not the older default main, to run the integrated Project 3 code.

Restricted full discovery and regression:
    python -B run_local_tests.py --no-conflict-recovery
This runs 178 of 180 tests, skips the two reset-based conflict tests, and blocks
Git reset. Git is confined to disposable local repositories and file transport;
global config/hooks are not used. Empty templates include only a local hooks
folder for the permission-denial fixtures. Without this flag the original suite
includes destructive resets inside disposable fixtures; that mode was NOT run.

Synthetic end-to-end verification (new output preserves the saved evidence):
    python -B verify_final_submission.py --output submission_verification_repeat.json
No UEMR/network access, exhaustive benchmark repetition or destructive Git
recovery is allowed by this script. It uses a temporary local bare repository.

Production (real messaging; run only for an authorized conversation):
    python -B MessengerApp.py [path-to-USAO-Enigma-Messenger-Repo]
With no path, the default is the sibling UEMR clone, or UEMR_PATH if set.
It pulls, validates usernames, reads using KRCCBreaker, appends a formatted line,
saves the entire conversation at k=5, commits and pushes. Existing k=1 files
are upgraded on save. The Git layer still contains destructive conflict recovery;
this task did not exercise it or send a real message. Review displayed history
carefully: heuristic recovery of short messages can be wrong.

Experimental local-only CLI, outside any Git checkout (PowerShell):
    python -B Project3Messenger.py "$env:TEMP/enigma-p3-demo" --k 2
This explicitly injects the exhaustive breaker, unlike production. It does not
publish; its default recovery timeout is 30 seconds, inadequate for k=5 reading.

Historical benchmark reproduction (do not repeat to read the saved results):
    python -B benchmark_krcc.py --max-k 5 --trials 3 --budget 1800 --seed 4163 --output benchmark_repeat.json
For an exact implementation comparison, use historical source at 0c8c9d5.
The default 20-second budget is exploratory; timeouts are never successful trials.

Historical column comparison, fixed c4f27b0 snapshot:
    python -B compare_recovery_methods.py --output column_comparison_repeat.json
This reproduces the old 26-test snapshot comparison, not the integrated breaker.
It reads local Git objects only; those historical objects must already exist.

13. INTEGRATED COLUMN ATTACK AND RECOVERY INTERFACE
KRCCBreaker defaults to max_k=12. ConversationManager supplies preferred_k=(5,1).
For each candidate k, the attack separates ASCII letters into rotating columns,
guesses each column's shift from 26 choices using English frequencies, and
polishes one key component at a time using whole-text scores. Candidate starts
now also include known speaker-name constraints (crib_guesses/name_constraints).
Scoring includes known speaker names in its word ratio. Preferred k values may
return early when format_ratio==1.0 and word_ratio>=0.5. Those tests are heuristics.

Without a confident preferred result, it searches k=1 through
max(1,min(max_k, ASCII_letter_count//4)). The preferred path can bypass that
four-letters-per-column bound, up to min(max_k, ASCII_letter_count), to use names
on short messages. This does not make short recovery unambiguous.

crack() returns BreakResult(k,key,plaintext,seconds,word_ratio,format_ratio).
recover() is the implemented ConversationManager adapter: returns (key,text),
with an integer key for k=1 and a tuple otherwise. The former return-type mismatch
is resolved. looks_solved means word_ratio>=0.5 OR format_ratio>=0.75; neither
recover() nor ConversationManager requires that flag before returning text.
Production has no recovery deadline parameter and can return an incorrect best
guess instead of raising. No universal success/time guarantee is implied.

crack_file() reads UTF-8 and normalizes CRLF. Steve added --write at 824bd7b:
    python -B KRCCBreaker.py --write path/to/authorized-synthetic/Amy-Bob.txt
It prints results and writes a sibling <stem>-SOLVED-Tatsiguia-Forero.txt if
looks_solved and seconds<=900.232292; otherwise it writes an UNSOLVED sibling.
The file contains the best plaintext attempt only; metadata is printed, not saved
inside it. is_result_file() makes the CLI skip existing result-file inputs.
The original ciphertext is not changed, but an existing same-name OUTPUT can be
overwritten. Use disposable copies and preserve existing results before running.
No Git push occurs in this tool. Tests verify synthetic output and original retention.

TIME_LIMIT_SECONDS is a POST-RECOVERY classification check, not an enforced
interrupting deadline. The CLI's 'looks SOLVED' text is a confidence heuristic;
the filename also applies elapsed time. False-positive SOLVED files are possible,
as the short-message counterexamples demonstrate. Inspect/validate each result
before any authorized submission, and retain actual timing evidence separately.
The tool's existence does not prove the required exercise files were submitted.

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

Historical verified comparison at c4f27b0 (before integration), unknown k, same three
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
inspected historical and integrated source, Leigha appears only in filename parsing/naming examples
such as Cc-Leigha.txt and Cc-Leigha-SOLVED-Tatsiguia-Forero.txt. No supporting
ciphertext, recovered plaintext, key, timing or authenticated outcome was found
in its code, tests or README. The tests explicitly use synthetic conversations.
Therefore this README records the reported topic without claiming an independent
recovery, sender verification or a compromise of the messenger. Steve should
supply approved evidence before a fuller assignment account is finalized.
No additional classmates' messages were accessed or attacked.

17. FINAL INTEGRATED UML
UML/Enigma_Messenger_UML_Diagrams_Project3.pdf retains four diagrams: use cases,
production classes, recovery/benchmark components, and the production message
sequence. It now shows k=5 saving, preferred (5,1) column recovery, the recover()
adapter, legacy upgrade, Git behavior and actual error/timeout limitations.
Production components are distinguished from exhaustive benchmarking and the
experimental local-only entry point. Original Group Project 1 and v1 PDFs remain
unchanged. There is no MasterListManager in the integrated architecture.

Editable source: UML/build_project3_uml.py. With ReportLab installed:
    python -B UML/build_project3_uml.py
ReportLab is documentation-only; application dependencies remain standard library.
The scoped .gitattributes PDF binary rule preserves rendered bytes.

18. COMPLETED INTEGRATION AND FAILURE BEHAVIOR
MessengerApp still delegates to ConversationManager and GitRepositoryManager.
ConversationManager now defaults to KRotatingCaesarCipher(5) and
KRCCBreaker(preferred_k=(5,1)); these defaults enable production integration
without rewriting MessengerApp. last_shift holds None, a legacy int, or a key
tuple. recover() returns the expected pair. random_keys ignores incompatible
previous keys so a legacy read can safely reach a k=5 save. A valid same-k tuple
is excluded from newly generated keys. The save_conversation return annotation
still says int, although default saves return a tuple; diagrams show actual values.

Case-insensitive filename lookup and speaker spelling are integrated. Filename
ordering uses case-insensitive names with preserved spelling. Usernames start
with an ASCII letter and contain only ASCII letters/digits. Each message is
collapsed to one line in '[user]: message' format. Files store neither k nor keys.
The reader heuristically infers keys/k; k=1 compatibility is verified on fixtures,
not guaranteed for every ambiguous ciphertext.

A raised recovery exception occurs before append/save; local verification found
the ciphertext unchanged. However, a plausible WRONG recovery need not raise an
error. Production has no deadline, and main catches GitError/interrupt/EOF but
not all recovery/file errors. The 30-second TimeoutError belongs to KCipherBreaker
and the experimental composition, not the default production reader.
GitAccessError preserves denied-push commits. The Git layer still aborts/rebases
and reset --hard on some conflicts. These paths can discard unsent work and were
explicitly not executed. No claim of fully safe conflict recovery is made.

19. LIMITATIONS AND REMAINING REQUIREMENTS
Short-message ambiguity: few letters per column do not uniquely constrain keys.
Using the existing synthetic '[Amy]: hi / [Bob]: yo' example and keys
(3,8,13,21,2), production recovery returned '[Amy]: so / [Bob]: ua'. Names matched
but the text did not. A separate authorized synthetic '[A]: hi / [B]: yo' case
returned '[A]: he / [A]: to': even speaker order/name recovery is not guaranteed.
Both results had format_ratio=1.0 and looks_solved=True. Longer names can help:
'[Alice]: hi / [Steve]: yo' recovered correctly with those keys. These are
counterexamples to absolute guarantees, not a claim that all short inputs fail.

Periodic unchanged letters: for one-based ASCII-letter position p,
    m = ((p-1)//k)+1; shift = m*key[(p-1)%k] mod 26.
When m is a multiple of 26, every column has effective shift zero. For k=5 the
blocks are 126-130, 256-260, 386-390, ... (130 apart). In general they are
26*k*t-k+1 through 26*k*t, for t=1,2,... . These are ASCII-letter positions in
the entire conversation INCLUDING speaker names, not raw file positions.
Punctuation, whitespace, digits and non-ASCII characters do not advance the count.
Some base keys also produce zero shifts sooner; these blocks are guaranteed
for all keys. This is inherent to the assigned cipher and was not redesigned.

Verified on test_KRCCBreaker.TestMessengerInterface.LONG: the three blocks
preserved 'estil', 'ibrar', 'ayBob'. Their raw one-based positions were
[174,176,177,178,179], [348,349,350,351,352], [520,521,525,526,527].
Steve's exact 'we now' exposed-text example was not found in an appropriate
provided fixture; it remains reported, not independently verified here.

Submission status and itemized evidence: SUBMISSION-CHECKLIST-Tatsiguia-Forero.txt.
The code works for the verified integrated scenarios, with the limitations above.
Remaining mandatory evidence: authorized SOLVED/UNSOLVED exercise/submission
artifacts and professor collaborator/invitation confirmation. Original assignment
handout and submission receipt were not present in the supplied project evidence.
Use <conversation>-SOLVED-Tatsiguia-Forero.txt or
<conversation>-UNSOLVED-Tatsiguia-Forero.txt under the provided naming convention;
confirm exact destination/content requirements from the professor's handout.
Interpret the exercise deadline as 900.232292 seconds under the group's exhaustive
measurement decision, not as proof that every attack needs that long.
No class-message exercise or result publication was done here. Leigha evidence
is still missing. A real between-computer Project 3 test remains unverified.
Review/approve integration of this finalization branch into project3; do not
claim main contains these final changes or that the full assignment is complete.

20. CONTRIBUTIONS AND FINAL REVIEW
Juan Forero: Project 2 dictionary/validation contributions; generalized k-RCC,
exhaustive recovery, synthetic benchmarks, original 19 added tests and local
composition; final README/UML, evidence-preserving verification, submission audit,
and isolated-runner correction for new denial fixtures/no-reset verification.
Steve Nguimsop Tatsiguia: original messenger; conversation/Git updates; column
attack, name-based guesses, preferred-k reading, recover adapter, k=5 production
integration, legacy-key generation fix, SOLVED/UNSOLVED writer and expanded tests.
These completed contributions are supported by source/history and local checks.
Reported class-message outcomes remain attributed rather than independently tested.

No production application source or existing test assertion was changed in this
finalization. All saved timing evidence and historical UML/backup files are
preserved. Verify the final regression log and submission audit, then integrate
only through an approved non-destructive action. Publication of this branch does
not itself complete the professor invitation or SOLVED/UNSOLVED submission.
