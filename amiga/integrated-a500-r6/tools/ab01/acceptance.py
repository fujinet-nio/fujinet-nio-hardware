"""Requirements stay fixed across schematic revisions. Only the inputs vary."""
from model import BASES, CONFIG, Gates, Responder, observe


def read(wired, address):
    return observe(wired, address=address, strobe=True, lanes=3)


def requirements(wired, latched=False):
    """latched is a hypothetical retained sample, never inferred from wiring."""
    rows = []

    def expect(code, title, actual, wanted):
        rows.append(dict(id=code, requirement=title, actual=actual,
                         expected=wanted, passed=actual == wanted))

    idle, low = observe(wired), observe(wired, True)
    old, new = BASES[:2]
    expect('AB01-01', 'Cold discovery when ready',
           Responder(wired).sample(read(wired, CONFIG)), 'config')

    # Make each output active before testing reset. A permanently disabled
    # model must not get credit for release.
    for code, title, field, drive, before, after in (
            ('02', 'Release XRDY during reset', 'wait', False, True, False),
            ('03', 'Disable read drive during reset', 'tx_lanes', True, 3, 0),
            ('04', 'Inhibit IRQ during reset', 'irq', False, True, False)):
        g = Gates()
        values = []
        for reset in (False, True):
            p = observe(wired, reset, strobe=True, address=old, lanes=3)
            out = g.step(p, reset=reset, drive=drive, irq=True)
            values.append(getattr(out, field))
        expect('AB01-' + code, title, values, [before, after])

    expect('AB01-05', 'RP can distinguish reset from idle', low != idle, True)

    def restart(missed=False, silent=False):
        fw = Responder(wired)
        if silent:
            fw.silent = True
        else:
            fw.assign(old)
            fw.irq = True
        fw.sample(idle)
        if not missed or (latched and low != idle):
            fw.sample(low)
        fw.sample(idle)
        return fw

    expect('AB01-06', 'Stop responding at old base',
           restart().sample(read(wired, old)), 'ignore')
    expect('AB01-07', 'Keep stale IRQ off after release',
           Gates().step(idle, irq=restart().irq).irq, False)
    fw = restart()
    scan = fw.sample(read(wired, CONFIG))
    expect('AB01-08', 'Rejoin warm discovery', scan, 'config')
    if scan == 'config':
        fw.assign(new)
    expect('AB01-09', 'Respond at reassigned base',
           fw.sample(read(wired, new)), 'read')
    expect('AB01-10', 'Rejoin discovery after shut-up',
           restart(silent=True).sample(read(wired, CONFIG)), 'config')
    expect('AB01-11', 'Recover from reset between polls',
           restart(missed=True).sample(read(wired, CONFIG)), 'config')
    return rows


def render(rows):
    failed = []
    for r in rows:
        state = 'PASS' if r['passed'] else 'FAIL'
        detail = ''
        if not r['passed']:
            detail = f"  (expected {r['expected']}, got {r['actual']})"
            failed.append(r['id'])
        print(f"{state}  {r['id']}  {r['requirement']}{detail}")
    print(f"\n{len(rows)-len(failed)}/{len(rows)} passed, {len(failed)} unmet")
    return 1 if failed else 0
