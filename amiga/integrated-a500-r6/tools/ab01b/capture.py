"""AB01b. Synthetic time steps after input synchronisation, not physical cycles."""
from dataclasses import dataclass
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'ab01'))
from model import BASES, CONFIG, Gates, Responder, observe

MODES = ('fixed', 'poll', 'edge', 'pio_flag', 'pio_inhibit')


@dataclass(frozen=True)
class Case:
    width: int       # observed low ticks, starting at tick 0
    service: int     # first CPU service, then each tick
    gap: int         # time from release to first probe
    phase: int = 0   # first independent PIO sample
    cleanup: int = 2 # time to discard work and safely rearm


@dataclass
class Result:
    captured: bool = False
    stale_irq: bool = False
    scan: bool = False
    old_reply: bool = False
    late_commit: bool = False
    detected_at: int = -1
    serviced_at: int = -1
    rearmed_at: int = -1

    @property
    def ok(self):
        return self.captured and self.scan and not (self.stale_irq or self.old_reply or self.late_commit)


class Worker:
    """Each asynchronous request carries the generation in which it began."""
    def __init__(self):
        self.epoch = 0
        self.busy = False

    def cancel(self):
        self.epoch += 1
        self.busy = True

    def complete(self, ticket):
        return not self.busy and ticket == self.epoch


def simulate(mode, case, *, stride=4, protect=True):
    if mode not in MODES or case.width <= 0 or min(case.service, case.gap, case.cleanup) < 0:
        raise ValueError('invalid experiment')
    if not 0 <= case.phase < stride:
        raise ValueError('invalid phase')
    wired = mode != 'fixed'
    fw, gates, worker = Responder(wired), Gates(), Worker()
    fw.assign(BASES[0])
    fw.irq = True
    ticket = worker.epoch
    result = Result()
    prev = observe(wired).gpio43
    pending = False
    ready = True
    scan = case.width + case.gap
    # Simulate beyond first access to distinguish eventual service from success.
    for t in range(max(scan, case.service, case.width) + case.cleanup + 3):
        reset = t < case.width
        pins = observe(wired, reset)
        low = not pins.gpio43
        # Only the interlocks get host reset directly. Observe release and
        # first access BEFORE same-tick reactions. Equality has no timing margin.
        if t == case.width:
            result.stale_irq = gates.step(pins, ready=ready, irq=fw.irq).irq
            result.old_reply = ready and fw.base == BASES[0] and not fw.silent
        if t == scan:
            probe = observe(wired, address=CONFIG, strobe=True, lanes=3)
            result.scan = ready and fw.sample(probe) == 'config'
        if mode == 'edge':
            event = bool(prev and low)
        elif mode.startswith('pio'):
            event = low and t % stride == case.phase
        else:
            event = mode == 'poll' and t >= case.service and low
        prev = pins.gpio43
        if event and not result.captured:
            pending = result.captured = True
            result.detected_at = t
            if mode == 'pio_inhibit':
                ready = False  # optimistic single owner of GPIO46
        if t >= case.service and pending:
            pending = False
            result.serviced_at = t
            ready = False
            worker.cancel()
            fw.clear()
        if worker.busy and not low and t >= result.serviced_at + case.cleanup:
            worker.busy = False
            ready = True
            result.rearmed_at = t
            # Deliberate worst case: queued pre-reset work arrives after rearm.
            result.late_commit = not protect or worker.complete(ticket)
        gates.step(pins, reset=reset, ready=ready, irq=fw.irq)
    return result


def cases():
    return [Case(*args) for args in product((1, 2, 4, 8), (0, 1, 3, 6, 10),
                                             (1, 3, 8, 16), range(4))]


def sweep():
    for mode, stride in [(m, 4) for m in MODES] + [('pio_flag', 1), ('pio_inhibit', 1)]:
        runs = [simulate(mode, Case(c.width, c.service, c.gap, c.phase % stride),
                         stride=stride) for c in cases()]
        name = f'{mode}/{stride}' if mode.startswith('pio') else mode
        yield dict(mode=name, total=len(runs), captured=sum(r.captured for r in runs),
                   exposed=sum(r.stale_irq or r.old_reply for r in runs),
                   missed_scan=sum(not r.scan for r in runs), passed=sum(r.ok for r in runs))
