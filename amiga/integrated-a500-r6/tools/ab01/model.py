"""AB01 settled event model. Positive booleans mean asserted except gpio43."""
from dataclasses import dataclass

CONFIG = 0xE80000
BASES = range(0xE90000, 0xF00000, 0x10000)


@dataclass(frozen=True)
class Pins:
    # Projected U20 inputs. Omit unrelated bits, hold data constant in the
    # indistinguishability test. No host reset or simulated time channel.
    gpio43: int
    address: int = 0
    strobe: bool = False
    lanes: int = 0
    read: bool = True
    data: int = 0


def observe(wired, reset=False, **signals):
    return Pins(int(wired and not reset), **signals)


class Responder:
    """Reference policy for a single A500 device. No wire-level ROM encoding."""
    def __init__(self, wired):
        self.wired = wired
        self.clear()

    def clear(self):
        self.base = None
        self.silent = self.irq = False
        self.pending = None

    def sample(self, pins):
        if self.wired and pins.gpio43 == 0:
            self.clear()
            return 'reset'
        if not pins.strobe:
            self.pending = None
            return 'idle'
        if self.silent or not pins.lanes:
            return 'ignore'
        if pins.address & 0xFF0000 != (CONFIG if self.base is None else self.base):
            return 'ignore'
        if self.base is None:
            return 'config'
        self.pending = 'read' if pins.read else 'write'
        return self.pending

    def assign(self, base):
        # Abstract completed configuration write, not an extra GPIO signal.
        if self.silent or self.base is not None or base not in BASES:
            raise ValueError('invalid assignment')
        self.base = base


@dataclass(frozen=True)
class Outputs:
    wait: bool
    tx_lanes: int
    rx: bool
    irq: bool


class Gates:
    """U61/U85, U64/U66, U84/U86, U71–73, U82, U93/U94.
    Other supplies, RP_RUN and RUN mode assumed valid. No propagation delays.
    """
    def __init__(self):
        self.acked = self.valid = self.ack = self.drive = False

    def step(self, pins, *, reset=False, armed=True, ready=True, berr=False,
             ack=False, drive=False, irq=False):
        safe = armed and ready and not reset and not berr
        cycle = safe and pins.strobe and pins.address >> 19 == 0b11101
        if not cycle:
            self.acked = self.valid = False
        else:
            if ack and not self.ack:
                self.acked = bool(pins.lanes)
            if drive and not self.drive:
                self.valid = True
        self.ack, self.drive = ack, drive
        return Outputs(cycle and not self.acked,
                       pins.lanes if cycle and pins.read and self.valid else 0,
                       cycle and not pins.read and not self.valid,
                       safe and irq)
