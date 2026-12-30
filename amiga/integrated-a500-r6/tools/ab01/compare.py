"""Show model outcomes independently of the regression test pass count."""
from model import BASES, CONFIG, Gates, Responder, observe


def experiment(wired, capture):
    fw, g = Responder(wired), Gates()
    def probe(address):
        return fw.sample(observe(wired, address=address, strobe=True, lanes=3))
    cold = probe(CONFIG)
    fw.assign(BASES[0])
    fw.irq = True
    probe(BASES[0])
    reset = observe(wired, True)
    during = g.step(reset, reset=True, irq=fw.irq)
    if capture:
        fw.sample(reset)
    fw.sample(observe(wired))
    after = g.step(observe(wired), irq=fw.irq)
    scan = probe(CONFIG)
    if scan == 'config':
        fw.assign(BASES[1])
    return (cold, during.irq, after.irq, scan, probe(BASES[0]), probe(BASES[1]))


if __name__ == '__main__':
    results = [experiment(False, True), experiment(True, True), experiment(True, False)]
    print('A500 reference model | GPIO43 reset cases are hypothetical')
    print(f'{"Observation":28} {"R6":12} {"Captured":12} Missed')
    for label, values in zip(('Cold scan when ready', 'IRQ during reset', 'IRQ after reset',
                              'Warm scan', 'Old address $E90000', 'New address $EA0000'),
                             zip(*results)):
        print(f'{label:28} ' + ' '.join(str(v).ljust(12) for v in values).rstrip())
