"""Compare native findings and measurements, ignoring report timestamps."""
from pathlib import Path
import sys,json
r,w=map(Path,sys.argv[1:])
def read(path):return json.loads(path.read_text())
for name in ('candidate','sd14'):
    a=read(w/(name+'-drc.json'))
    assert a['violations']==read(r/'er-14/drc14.json')['violations']
    assert not a['unconnected_items'] and not a['schematic_parity']
    assert read(w/(name+'-erc.json'))['sheets']==read(r/'er-14/erc14c.json')['sheets']
for n,stem in [(12,'esp'),(13,'host'),(13,'model'),(14,'screen')]:
    assert read(w/(stem+'.json'))==read(r/f'er-{n}'/(stem+'.json'))
print('ER12–14 reports match')
