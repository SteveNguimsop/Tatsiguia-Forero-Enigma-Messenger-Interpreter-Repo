"""Reproducible, synthetic-only exhaustive recovery benchmark; no Git or network."""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import random
import statistics
import subprocess
import time
from datetime import datetime, timezone

from KCipherBreaker import KCipherBreaker
from KRotatingCaesarCipher import KRotatingCaesarCipher

MESSAGE = ('[Alice]: Hello Bob, are we meeting after class tomorrow?\n'
           '[Bob]: Yes, bring the project notes and the homework to school.\n')
MESSAGES = (
    MESSAGE,
    '[Alice]: Can you bring the homework to class tomorrow?\n'
    '[Bob]: Yes, we can study together after school on friday.\n',
    '[Alice]: Are you ready for the exam on monday morning?\n'
    '[Bob]: Yes, the teacher said to read the book and our notes.\n',
)


def run(max_k, trials, budget, seed, output):
    if max_k < 1 or not 2 <= trials <= 25 or not math.isfinite(budget) or budget <= 0:
        raise ValueError('Use positive k/finite budget and 2 through 25 distinct-key trials.')
    rng = random.Random(seed)
    hardware = {'platform': platform.platform(), 'python': platform.python_version(),
                'processor': platform.processor(), 'logical_cpus': os.cpu_count()}
    if os.name == 'nt':
        info = subprocess.run(['powershell', '-NoProfile', '-Command',
                               'Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors | ConvertTo-Json'],
                              capture_output=True, text=True)
        hardware['cpu_details'] = json.loads(info.stdout) if info.returncode == 0 else 'Unavailable: hardware query failed'
    report = {'hardware': hardware, 'seed': seed, 'trials_per_k': trials,
              'budget_seconds_per_trial': budget, 'threshold_seconds': 180,
              'messages': MESSAGES, 'message_lengths': list(map(len, MESSAGES)),
              'started_utc': datetime.now(timezone.utc).isoformat(),
              'source_sha256': {name: hashlib.sha256(Path(name).read_bytes()).hexdigest()
                                for name in ('benchmark_krcc.py', 'KCipherBreaker.py',
                                             'KRotatingCaesarCipher.py', 'CipherBreaker.py')},
              'dictionary_sha256': hashlib.sha256(Path('english_words.txt').read_bytes()).hexdigest(),
              'method': 'Full lexicographic search of 26**k keys; format, words, frequency ranking; known k and speaker names; no key/plaintext oracle inside search.',
              'conditions': 'Single process, serial trials, no deliberate delays; no concurrent agent tests or heavy work. OS load and power settings uncontrolled. Setup/encryption excluded from perf_counter interval. Same three-message cycle for every k.',
              'results': [], 'selected_k': None}
    for k in range(1, max_k + 1):
        rows = []
        group = {'k': k, 'keyspace': 26 ** k, 'trials': rows,
                 'average_recovery_seconds': None}
        report['results'].append(group)
        used = set()
        for trial in range(trials):
            cipher = KRotatingCaesarCipher(k, rng)
            keys = cipher.random_keys()
            while keys in used:
                keys = cipher.random_keys()
            used.add(keys)
            message = MESSAGES[trial % len(MESSAGES)]
            ciphertext = cipher.encrypt(message, keys)
            breaker = KCipherBreaker(k, budget)
            print('Starting k={}, trial={}, keys={}, characters={}'.format(
                k, trial + 1, keys, len(message)), flush=True)
            start = time.perf_counter()
            try:
                recovered_keys, text = breaker.crack(ciphertext, ('Alice', 'Bob'))
                elapsed = time.perf_counter() - start
                row = {'status': 'complete', 'correct': text == message,
                       'recovered_keys': recovered_keys, 'recovered_plaintext': text}
            except TimeoutError:
                elapsed = time.perf_counter() - start
                row = {'status': 'timeout', 'correct': None}
            row.update(trial=trial + 1, keys=keys, seconds=elapsed,
                       candidates=breaker.candidates_tried, plaintext=message,
                       ciphertext=ciphertext)
            rows.append(row)
            output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
            print(k, {key: row[key] for key in ('trial', 'status', 'correct', 'seconds', 'candidates')}, flush=True)
        complete = all(r['status'] == 'complete' and r['correct'] for r in rows)
        average = statistics.mean(r['seconds'] for r in rows) if complete else None
        group['average_recovery_seconds'] = average
        if average is not None and average > 180:
            report['selected_k'] = k
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        if not complete or report['selected_k'] is not None:
            break
    report['finished_utc'] = datetime.now(timezone.utc).isoformat()
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-k', type=int, default=5)
    parser.add_argument('--trials', type=int, default=3)
    parser.add_argument('--budget', type=float, default=20)
    parser.add_argument('--seed', type=int, default=4163)
    parser.add_argument('--output', type=Path, default=Path('benchmark_results.json'))
    args = parser.parse_args()
    run(args.max_k, args.trials, args.budget, args.seed, args.output)
