import unittest
from capture import Case, simulate, cases, Worker, MODES


class CaptureTests(unittest.TestCase):
    def test_fixed_never_receives_hidden_reset(self):
        for c in cases():
            r = simulate('fixed', c)
            self.assertFalse(r.captured or r.scan)
            self.assertTrue(r.stale_irq and r.old_reply)

    def test_poll_requires_overlap(self):
        for c in cases():
            self.assertEqual(simulate('poll', c).captured, c.service < c.width)

    def test_edge_retained_but_not_safe(self):
        r = simulate('edge', Case(1, 6, 16))
        self.assertTrue(r.captured and r.scan and r.stale_irq and r.old_reply)
        self.assertFalse(r.ok)

    def test_pio_phase_and_sampling(self):
        for c in cases():
            self.assertEqual(simulate('pio_flag', c).captured, c.phase < c.width)

    def test_service_too_late_even_when_inhibited(self):
        r = simulate('pio_inhibit', Case(4, 10, 3, 1))
        self.assertFalse(r.stale_irq or r.old_reply or r.scan)
        self.assertEqual(r.rearmed_at, 12)

    def test_independent_inhibit_helps(self):
        c = Case(4, 6, 8, 1)
        self.assertFalse(simulate('pio_flag', c).ok)
        self.assertTrue(simulate('pio_inhibit', c).ok)

    def test_rearm_same_tick_misses_deadline(self):
        self.assertFalse(simulate('edge', Case(2, 1, 1)).scan)
        self.assertTrue(simulate('edge', Case(2, 1, 2)).ok)

    def test_worker_quiescence_and_stale_completion(self):
        w = Worker()
        ticket = w.epoch
        w.cancel()
        self.assertFalse(w.complete(w.epoch))
        w.cancel()
        w.busy = False
        self.assertFalse(w.complete(ticket))
        self.assertTrue(w.complete(w.epoch))
        c = Case(8, 1, 8)
        self.assertTrue(simulate('edge', c).ok)
        self.assertTrue(simulate('edge', c, protect=False).late_commit)
        self.assertFalse(simulate('edge', c, protect=False).ok)

    def test_all_scenarios_against_timing_oracle(self):
        for c in cases():
            for m in MODES:
                detected = dict(fixed=None, poll=c.service, edge=0,
                                pio_flag=c.phase, pio_inhibit=c.phase)[m]
                seen = detected is not None and detected < c.width
                safe = seen and (m == 'pio_inhibit' or c.service < c.width)
                timely = seen and max(detected, c.service) + c.cleanup < c.width + c.gap
                r = simulate(m, c)
                self.assertEqual((r.captured, r.scan, r.ok), (seen, timely, safe and timely), (c,m))

    def test_fast_pio_still_needs_a_deadline(self):
        for c in cases():
            r = simulate('pio_inhibit', Case(c.width, c.service, c.gap), stride=1)
            self.assertTrue(r.captured)
            self.assertFalse(r.stale_irq or r.old_reply)
            self.assertEqual(r.ok, c.service + c.cleanup < c.width + c.gap)
