"""Default gate uses only the verified development schematic."""
import argparse
import io
import contextlib
import json
import sys
import unittest
from acceptance import requirements, render
from check_board import verified_pins, reset_wired, HERE


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    with contextlib.redirect_stdout(sys.stderr):
        pins = verified_pins()
        wired = reset_wired(pins)
        suite = unittest.defaultTestLoader.discover(str(HERE), pattern='test_*.py')
        log = io.StringIO()
        outcome = unittest.TextTestRunner(stream=log, verbosity=0).run(suite)
        if not outcome.wasSuccessful() or not outcome.testsRun:
            raise RuntimeError("Framework self-check failed\n" + log.getvalue())
    rows = requirements(wired)
    failures = [r['id'] for r in rows if not r['passed']]
    if not rows:
        raise RuntimeError('No requirements collected')
    status = 'REQUIREMENTS UNMET' if failures else 'MODEL REQUIREMENTS MET'
    if args.json:
        print(json.dumps(dict(status=status, entries=len(pins), source=pins['U43.5'],
                              self_checks=outcome.testsRun, failed=failures, requirements=rows),
                         indent=2))
        return int(bool(failures))
    print(f"Verified {len(pins)} schematic entries. U43.5 = {pins['U43.5']}")
    print(f"{outcome.testsRun} framework checks passed. These check the simulator only.\n")
    print("A500 R6 | Warm reset acceptance | reference model")
    code = render(rows)
    print(status)
    return code


if __name__ == '__main__':
    try:
        sys.exit(run())
    except Exception as exc:
        if '--json' in sys.argv:
            print(json.dumps(dict(status='UNVERIFIED', error=str(exc))))
        else:
            print(f'UNVERIFIED  {exc}', file=sys.stderr)
        sys.exit(2)
