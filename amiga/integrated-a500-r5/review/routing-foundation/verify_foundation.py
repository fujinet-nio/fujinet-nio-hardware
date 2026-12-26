#!/usr/bin/python3
"""Read-only placement and pin-connectivity comparison; no CAD writes."""
import collections
import hashlib
import importlib.util
import json
import subprocess
import tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
spec = importlib.util.spec_from_file_location('checks', REPO/'tools/kicad/krt/verify.py')
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
old = HERE.parent/'routing-readiness/candidate/integrated-a500-r5.kicad_pcb'
new = HERE/'candidate/integrated-a500-r5.kicad_pcb'
names = dict(json.loads((HERE/'net-renames.json').read_text()))
a, b = checks.objects(old), checks.objects(new)
preserved = ['footprint', 'group', 'gr_line', 'gr_arc', 'gr_rect', 'gr_text', 'layers']
def renamed(counter):
    result = collections.Counter()
    for item, count in counter.items():
        for before, after in names.items():
            item = item.replace(json.dumps(before), json.dumps(after))
        # The read-only parser retains quotes as part of string tokens.
        for before, after in names.items():
            item = item.replace(before, after)
        result[item] += count
    return result
changed = [key for key in preserved if renamed(a[key]) != b[key]]
with tempfile.TemporaryDirectory(prefix='r5-net-check-') as td:
    nets = []
    for i, pcb in enumerate([old, new]):
        xml = Path(td)/f'{i}.xml'
        subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml',
                        '-o', str(xml), str(pcb.with_suffix('.kicad_sch'))],
                       check=True, stdout=subprocess.DEVNULL)
        nets.append({names.get(n.attrib['name'], n.attrib['name']):
                     sorted((p.attrib['ref'], p.attrib['pin']) for p in n.findall('node'))
                     for n in ET.parse(xml).findall('.//nets/net')})
report = {'changed_preserved_sections': changed,
          'all_pin_to_net_sets_equal_after_name_map': nets[0] == nets[1],
          'authoritative_pcb_sha256': hashlib.sha256(
              (HERE.parents[1]/'integrated-a500-r5.kicad_pcb').read_bytes()).hexdigest(),
          'candidate_sha256': hashlib.sha256(new.read_bytes()).hexdigest()}
print(json.dumps(report, indent=2))
assert not changed and nets[0] == nets[1]
assert report['authoritative_pcb_sha256'] == '51f08ba681685ddbd199e7bb4e1fdf27f17a219cd9151cb8a131cade5c910895'
