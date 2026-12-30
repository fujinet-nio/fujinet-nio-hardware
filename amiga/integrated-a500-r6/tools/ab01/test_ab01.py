"""Fixed model fixtures. For live acceptance use sh run.sh."""
import json
import unittest
from dataclasses import replace
from check_board import HERE, check
from model import BASES, CONFIG, Gates, Outputs, Responder, observe

OFF = Outputs(False, 0, False, False)


def cycle(wired, address=CONFIG, **kwargs):
    return observe(wired, address=address, strobe=True, lanes=3, **kwargs)


class ResetTests(unittest.TestCase):
    def test_pin_guard_detects_changed_reset_source(self):
        pins = json.loads((HERE / 'pins.json').read_text())
        check(pins)
        pins['U43.5'] = '/unexpected'
        with self.assertRaisesRegex(ValueError, 'U43.5'):
            check(pins)

    def test_indistinguishable_idle_and_warm_reset(self):
        # Same elapsed time, inactive /AS and stable bus. The two histories
        # require different responses to the same subsequent old-base read.
        for wired in (False, True):
            def trace(reset):
                return [observe(wired), observe(wired, reset), observe(wired),
                        cycle(wired, BASES[0])]
            self.assertEqual(trace(False) == trace(True), not wired)
            for reset in (False, True):
                fw = Responder(wired)
                fw.assign(BASES[0])
                replies = [fw.sample(p) for p in trace(reset)]
                self.assertEqual(replies[-1], 'ignore' if wired and reset else 'read')

    def test_cold_ready_and_no_early_access(self):
        for wired in (False, True):
            pins = cycle(wired)
            fw = Responder(wired)
            self.assertEqual(Gates().step(pins, ready=False), OFF)
            self.assertEqual(fw.sample(pins), 'config')
            self.assertTrue(Gates().step(pins).wait)

    def test_rescan_and_old_address(self):
        for wired in (False, True):
            for old in BASES:
                for new in BASES:
                    if new == old:
                        continue
                    fw = Responder(wired)
                    fw.assign(old)
                    fw.sample(observe(wired, True))
                    fw.sample(observe(wired))
                    reply = fw.sample(cycle(wired))
                    if wired:
                        self.assertEqual(reply, 'config')
                        fw.assign(new)
                        self.assertEqual(fw.sample(cycle(wired, old)), 'ignore')
                        self.assertEqual(fw.sample(cycle(wired, new)), 'read')
                    else:
                        self.assertEqual(reply, 'ignore')
                        self.assertEqual(fw.sample(cycle(wired, old)), 'read')

    def test_silenced_device(self):
        for wired in (False, True):
            fw = Responder(wired)
            fw.silent = True  # after abstract shut-up write
            fw.sample(observe(wired, True))
            self.assertEqual(fw.sample(cycle(wired)), 'config' if wired else 'ignore')

    def test_missed_pulse(self):
        fw = Responder(True)
        fw.assign(BASES[0])
        fw.sample(observe(True))
        # Physical reset between software samples, no latched notification.
        self.assertEqual(Gates().step(cycle(True, reset=True), reset=True), OFF)
        fw.sample(observe(True))
        self.assertEqual(fw.sample(cycle(True)), 'ignore')

    def test_reset_mid_transfer(self):
        for wired in (False, True):
            for read in (False, True):
                for lanes in (1, 2, 3):
                    for phase in ('wait', 'prepared', 'acknowledged'):
                        with self.subTest(wired=wired, read=read, lanes=lanes, phase=phase):
                            fw, gates = Responder(wired), Gates()
                            fw.assign(BASES[0])
                            fw.irq = True
                            p = replace(cycle(wired, BASES[0], read=read), lanes=lanes)
                            fw.sample(p)
                            self.assertTrue(gates.step(p, irq=True).wait)
                            drive = read and phase != 'wait'
                            out = gates.step(p, drive=drive, irq=True)
                            self.assertEqual(out.tx_lanes, lanes if drive else 0)
                            self.assertEqual(out.rx, not read)
                            ack = phase == 'acknowledged'
                            self.assertEqual(gates.step(p, drive=drive, ack=ack).wait, not ack)
                            low = replace(p, gpio43=0)
                            self.assertEqual(gates.step(low, reset=True, ack=ack,
                                                        drive=drive, irq=fw.irq), OFF)
                            fw.sample(low)
                            self.assertEqual(fw.pending is None, wired)
                            self.assertFalse(gates.valid or gates.acked)
                            idle = observe(wired)
                            fw.sample(idle)
                            self.assertEqual(gates.step(idle, irq=fw.irq).irq, not wired)
                            self.assertTrue(gates.step(cycle(wired)).wait)

    def test_held_requests_require_fresh_edges(self):
        g, p = Gates(), cycle(False)
        self.assertEqual(g.step(p, ack=True, drive=True), Outputs(False, 3, False, False))
        self.assertEqual(g.step(p, reset=True, ack=True, drive=True), OFF)
        self.assertEqual(g.step(p, ack=True, drive=True), Outputs(True, 0, False, False))
        g.step(p)
        self.assertEqual(g.step(p, drive=True).tx_lanes, 3)
        self.assertFalse(g.step(p, drive=True, ack=True).wait)

    def test_window_and_inhibits(self):
        for n in range(32):
            p = cycle(False, n << 19)
            self.assertEqual(Gates().step(p).wait, n == 29)
            for inhibit in (dict(armed=False), dict(ready=False), dict(berr=True),
                            dict(reset=True)):
                self.assertEqual(Gates().step(p, irq=True, drive=True, **inhibit), OFF)

    def test_unowned_wait_and_early_ack(self):
        g, p = Gates(), cycle(False, BASES[-1])
        self.assertEqual(Responder(False).sample(p), 'ignore')
        self.assertTrue(g.step(replace(p, lanes=0), ack=True).wait)
        self.assertTrue(g.step(p, ack=True).wait)
        g.step(p)
        # Abstract bus service must release even an unclaimed wait without TX.
        self.assertEqual(g.step(p, ack=True), OFF)
