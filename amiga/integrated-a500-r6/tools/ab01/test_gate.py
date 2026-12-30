"""Exercise the scoring logic against explicit fixtures, never the live revision."""
import contextlib
import io
import json
import unittest
from acceptance import requirements, render
from check_board import HERE, reset_wired, check


class AcceptanceRunner(unittest.TestCase):
    def test_same_requirements_across_fixtures(self):
        variants = [requirements(False), requirements(True), requirements(True, True)]
        contract = [(r['id'], r['requirement'], r['expected']) for r in variants[0]]
        self.assertEqual(len(set(x[0] for x in contract)), 11)
        for rows in variants:
            self.assertEqual([(r['id'], r['requirement'], r['expected']) for r in rows], contract)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual([render(rows) for rows in variants], [1, 1, 0])
        self.assertEqual([r['id'] for r in variants[1] if not r['passed']], ['AB01-11'])

    def test_wiring_selection_and_drift(self):
        pins = json.loads((HERE / 'pins.json').read_text())
        for source, wired in [('/GND', False), ('/AMIGA_RESET_N_C', True)]:
            self.assertEqual(reset_wired(dict(pins, **{'U43.5': source})), wired)
        bad = dict(pins, **{'U43.5': '/unreviewed'})
        with self.assertRaises(ValueError):
            reset_wired(bad)
        with self.assertRaises(ValueError):
            check(bad)

    def test_one_regression_is_red(self):
        rows = requirements(True, True)
        rows[0].update(passed=False, actual='ignore')
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(render(rows), 1)
        self.assertIn('FAIL  AB01-01', out.getvalue())
