"""Read a fixed local Git snapshot; test Steve's attack on our synthetic data only.

No fetch, checkout, message-repository access, or exhaustive search is performed.
The snapshot is disposable; Steve's branch and source are never modified.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import importlib
import io
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
from time import perf_counter
import unittest


STEVE_REVISION = 'c4f27b05ccae9c57f8fb9f69319a9f01e99cef48'
SNAPSHOT_FILES = ('KRCCBreaker.py', 'test_KRCCBreaker.py', 'CipherBreaker.py',
                  'RotatingCaesarCipher.py', 'english_words.txt')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('column_comparison_results.json'))
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Choose a new output path to preserve existing evidence.')
    repo = Path(__file__).resolve().parent
    benchmark_bytes = (repo / 'benchmark_results.json').read_bytes()
    benchmark = json.loads(benchmark_bytes)
    source_hashes = {}
    with tempfile.TemporaryDirectory(prefix='enigma_column_review_') as temp:
        folder = Path(temp)
        for name in SNAPSHOT_FILES:
            content = subprocess.check_output(
                ['git', '-C', str(repo), 'show', STEVE_REVISION + ':' + name])
            (folder / name).write_bytes(content)
            source_hashes[name] = hashlib.sha256(content).hexdigest()
        # Git blobs use LF; compare normalized local text for CRLF checkouts.
        assert (folder / 'english_words.txt').read_text() == (repo / 'english_words.txt').read_text()
        sys.path.insert(0, str(folder))
        try:
            module = importlib.import_module('KRCCBreaker')
            tests = unittest.defaultTestLoader.loadTestsFromName('test_KRCCBreaker')
            stream = io.StringIO()
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(tests)
            print(stream.getvalue(), flush=True)
            rows = []
            for trial in next(g for g in benchmark['results'] if g['k'] == 5)['trials']:
                breaker = module.KRCCBreaker()  # default max_k=12; true k is not supplied
                start = perf_counter()
                recovered = breaker.crack(trial['ciphertext'], ('Alice', 'Bob'))
                elapsed = perf_counter() - start
                row = dict(trial=trial['trial'], seconds=elapsed, recovered_k=recovered.k,
                           recovered_key=recovered.key, recovered_plaintext=recovered.plaintext,
                           exact_plaintext=recovered.plaintext == trial['plaintext'],
                           exact_key=list(recovered.key) == trial['keys'],
                           looks_solved=recovered.looks_solved,
                           word_ratio=recovered.word_ratio, format_ratio=recovered.format_ratio,
                           exhaustive_seconds=trial['seconds'])
                rows.append(row)
                print('Comparison:', row, flush=True)
            report = dict(
                observed_utc=datetime.now(timezone.utc).isoformat(),
                steve_revision=STEVE_REVISION, snapshot_sha256=source_hashes,
                benchmark_sha256=hashlib.sha256(benchmark_bytes).hexdigest(),
                python=platform.python_version(), platform=platform.platform(),
                processor=platform.processor(),
                conditions='Same computer, dictionary and saved three k=5 ciphertexts; serial trials after Steve tests; default max_k=12; known Alice/Bob names; keys and true k not supplied; perf_counter around crack only. Different date from exhaustive run; uncontrolled OS load/power. No exhaustive rerun.',
                tests=dict(run=result.testsRun, failures=len(result.failures),
                           errors=len(result.errors), skipped=len(result.skipped),
                           output=stream.getvalue()),
                trials=rows, all_exact=all(r['exact_plaintext'] for r in rows),
                average_seconds=statistics.mean(r['seconds'] for r in rows),
                temporary_snapshot_removed_on_exit=True)
        finally:
            sys.path.pop(0)
    args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())
