"""Compare synthetic policies. Retain the separate development gate verdict."""
import json
import subprocess
import sys
import unittest
import io
from pathlib import Path

from capture import sweep, Case, simulate

HERE = Path(__file__).resolve().parent


def main():
    gate = subprocess.run([sys.executable, '-B', str(HERE.parent/'ab01/verify.py'), '--json'],
                          capture_output=True, text=True)
    if gate.returncode not in (0, 1):
        raise RuntimeError(gate.stdout + gate.stderr)
    info = json.loads(gate.stdout)
    if info['source'] != '/GND':
        raise RuntimeError('Re-evaluate the AB01b fixed-low baseline for this revision')
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log).run(
        unittest.defaultTestLoader.discover(str(HERE), pattern='test_capture.py'))
    if not result.wasSuccessful() or not result.testsRun:
        raise RuntimeError(log.getvalue())
    print(f"R6 acceptance: {info['status']} | U43.5 = {info['source']}")
    print('Unmet:', ', '.join(info['failed']) or 'none')
    print(f"Checked {info['entries']} schematic entries and {result.testsRun} timing model tests")
    print('\nSynthetic schedules only. Counts are not probabilities.')
    print('Mode               Total   Seen   Exposed   Missed scan   All checks')
    for row in sweep():
        print('{mode:18} {total:5} {captured:6} {exposed:9} {missed_scan:13} {passed:12}'.format(**row))
    print('\nExample: falling edge 0, release 4, first CPU service 6, scan 12')
    for m in ('edge', 'pio_flag', 'pio_inhibit'):
        r = simulate(m, Case(4, 6, 8, 1))
        print(f'{m:13} detect={r.detected_at}, stale IRQ={r.stale_irq}, rearm={r.rearmed_at}, scan={r.scan}')
    print('\nDevelopment verdict (AB01):', info['status'])
    return gate.returncode


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as error:
        print('UNVERIFIED', error, file=sys.stderr)
        sys.exit(2)
