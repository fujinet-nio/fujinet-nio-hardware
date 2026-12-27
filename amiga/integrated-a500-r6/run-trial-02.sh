#!/usr/bin/env bash
# Route the pinned revised-placement R6 Trial 02 on a fresh copy; never edits the root PCB.
set -eo pipefail
case "${1:-}" in
  '') mode=run ;;
  --prepare-only) mode=prepare ;;
  -h|--help) echo 'Usage: run-trial-02.sh [--prepare-only]'; exit 0 ;;
  *) echo 'Unknown option; use --help.' >&2; exit 64 ;;
esac
[[ $# -le 1 ]] || exit 64
r6_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
hardware_root="$(git -C "$r6_dir" rev-parse --show-toplevel)"
workspace_root="$(cd -- "$hardware_root/../.." && pwd)"
source "$workspace_root/scripts/env.sh"
set -u
for tool in git kelvin kicad-cli; do command -v "$tool" >/dev/null; done
/usr/bin/python3 -c 'import pcbnew' >/dev/null
exec /usr/bin/python3 -u - "$r6_dir" "$hardware_root" "$mode" <<'PY'
import collections, datetime, hashlib, io, json, os, pathlib, shutil, signal
import subprocess, sys, tarfile, tempfile, time
P = pathlib.Path
r6, repo, mode = P(sys.argv[1]), P(sys.argv[2]), sys.argv[3]
revision = 'b8edca63d2f6e498fd9ccc62eda6152fa0a7abcd'
prefix = 'amiga/integrated-a500-r6/trials/02'
base = 'integrated-a500-r5'
run = P(tempfile.mkdtemp(prefix='02-long-' + datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ-'), dir=r6/'trials'))
def save(name, value):
    target = run/name
    temporary = target.with_name(target.name + '.tmp')
    temporary.write_text(json.dumps(value, indent=2) + '\n')
    temporary.replace(target)
def gitfile(path):
    return subprocess.check_output(['git', '-C', str(repo), 'show', revision + ':' + path])
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def check(argv, stem):
    with (run/(stem+'.stdout.log')).open('w') as out, (run/(stem+'.stderr.log')).open('w') as err:
        try: code = subprocess.run(argv, stdout=out, stderr=err).returncode
        except OSError as exc: err.write(str(exc)); code = 127
    checks[stem] = {'command': list(map(str, argv)), 'exit_code': code}
    save('validation-commands.json', checks)
    return code

print('Results:', run, flush=True)
save('state.json', {'state':'preparing', 'pid':os.getpid(), 'source_commit':revision, 'mode':mode})
archive = subprocess.check_output(['git','-C',str(repo),'archive',revision,prefix+'/project'])
seed = run/'seed'
with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
    tar.extractall(seed, filter='data')
shutil.move(str(seed/prefix/'project'), run/'project')
shutil.rmtree(seed)
command = json.loads(gitfile(prefix+'/command.json'))
scope = json.loads(gitfile(prefix+'/scope.json'))
original_command = command[:]
command[3] = str(run/'project'/(base+'.kicad_pcb'))
command[command.index('--max-seconds')+1] = '43200'  # 12 hours; NO external timeout.
assert '--shove' in command and '--force' in command and '--retry' not in command
assert command[command.index('--check')+1] == 'full'
assert [command[i+1] for i,x in enumerate(command) if x=='--net'] == scope['selected_nets']
save('original-command.json', original_command)
save('command.json', command)
save('scope.json', scope)
shutil.copy2(run/'project'/(base+'.kicad_pcb'), run/'input.kicad_pcb')
save('input-hashes.json', {str(p.relative_to(run/'project')):digest(p) for p in (run/'project').rglob('*') if p.is_file()})
protected = [p for folder in (r6, r6.parent/'integrated-a500-r5') for p in folder.iterdir()
             if p.suffix in ('.kicad_pcb','.kicad_pro','.kicad_sch','.kicad_dru')]
protected += [p for folder in (r6/'trials/02/project', r6/'trials/01-long-20261227T170611Z-saboxuhu') for p in folder.rglob('*') if p.is_file()]
protected_hashes = {str(p):digest(p) for p in protected}
save('protected-input-hashes.json', protected_hashes)
save('versions.json', {tool:subprocess.check_output([tool,'--version'],text=True).strip() for tool in ('kelvin','kicad-cli')})
(run/'verification-script-used.py.txt').write_bytes(gitfile('amiga/integrated-a500-r6/evidence/verify-board.py'))
checks = {}
started = time.monotonic()
router_code = None
received_signals = []
if mode == 'run':
    save('state.json', {'state':'routing', 'pid':os.getpid(), 'source_commit':revision, 'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
    print('Kelvin: 211 selected nets; 43200-second internal budget; no external timeout.', flush=True)
    with (run/'stdout.json').open('w') as out, (run/'stderr.log').open('w') as err:
        process = subprocess.Popen(command, stdout=out, stderr=err)
        def forward(signum, frame):
            received_signals.append(signum)
            if process.poll() is None:
                try: process.send_signal(signum)
                except ProcessLookupError: pass
        previous = {s:signal.signal(s,forward) for s in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP)}
        try: router_code = process.wait()  # Deliberately no timeout/watchdog.
        finally:
            for s, handler in previous.items(): signal.signal(s,handler)
else:
    (run/'stdout.json').write_text('')
    (run/'stderr.log').write_text('')
save('runtime.json', {'executed':mode=='run', 'exit_code':router_code, 'runtime_seconds':round(time.monotonic()-started,3),
                     'internal_budget_seconds':43200, 'external_timeout':None, 'received_signals':received_signals})
# Preserve Kelvin's raw project, even if invalid. Refill only a separate check copy.
save('raw-result-hashes.json', {str(p.relative_to(run/'project')):digest(p) for p in (run/'project').rglob('*') if p.is_file()})
shutil.copytree(run/'project', run/'checked-project')
board = run/'checked-project'/(base+'.kicad_pcb')
save('state.json', {'state':'validating', 'pid':os.getpid(), 'router_exit_code':router_code})
check(['kicad-cli','pcb','drc','--refill-zones','--save-board','--schematic-parity','--format','json','-o',str(run/'drc.json'),str(board)], 'drc')
check(['kicad-cli','sch','erc','--format','json','-o',str(run/'erc.json'),str(board.with_suffix('.kicad_sch'))], 'erc')
if (run/'drc.json').exists():
    # Execute the captured verifier with its original __file__ for repository-relative baselines.
    loader = "import sys; from pathlib import Path; exec(compile(Path(sys.argv[4]).read_text(), sys.argv[5], 'exec'), {'__file__':sys.argv[5], '__name__':'__main__'})"
    check([sys.executable,'-c',loader,str(board),str(run/'drc.json'),str(run/'verification.json'),str(run/'verification-script-used.py.txt'),str(r6/'evidence/verify-board.py')], 'manufacturing-connectivity')
# Native read-back comparison: placement, fields, locks/groups and excluded USB.
comparison_code = r'''
import pcbnew as p,sys,json,os
from pathlib import Path
old=p.LoadBoard(sys.argv[1]);new=p.LoadBoard(sys.argv[2])
def fp(b):
 return {f.GetReference():(f.m_Uuid.AsString(),f.GetPosition().x,f.GetPosition().y,f.GetOrientationDegrees(),f.GetLayer(),f.IsLocked(),[(t.GetText(),t.GetPosition().x,t.GetPosition().y,t.GetTextSize().x,t.GetTextSize().y,t.GetTextAngle().AsDegrees(),t.IsVisible()) for t in (f.Reference(),f.Value())]) for f in b.GetFootprints()}
def groups(b):return sorted((g.m_Uuid.AsString(),g.GetName(),g.IsLocked(),sorted(x.m_Uuid.AsString() for x in g.GetItems())) for g in b.Groups())
a,z=fp(old),fp(new);excluded=set(json.load(open(sys.argv[3]))['excluded_usb_nets'])
v={'changed_footprints_or_fields':[k for k in a.keys()|z.keys() if a.get(k)!=z.get(k)],'groups_equal':groups(old)==groups(new),'unexpected_USB_copper':[t.m_Uuid.AsString() for t in new.GetTracks() if str(t.GetNetname()) in excluded]}
Path(sys.argv[4]).write_text(json.dumps(v,indent=2));os._exit(0)
'''
check([sys.executable,'-c',comparison_code,str(run/'input.kicad_pcb'),str(board),str(run/'scope.json'),str(run/'placement-preservation.json')], 'placement-preservation')
changed_protected = [path for path,sha in protected_hashes.items() if not P(path).exists() or digest(P(path)) != sha]
changed_rules = [ext for ext in ('kicad_pro','kicad_dru') if (run/'project'/(base+'.'+ext)).read_bytes() != gitfile(prefix+'/project/'+base+'.'+ext)]
def stackup_text(path):
    lines = path.read_text().splitlines()
    start = next(i for i,line in enumerate(lines) if line.strip().startswith('(stackup'))
    indent = lines[start][:len(lines[start])-len(lines[start].lstrip())]
    end = next(i for i in range(start+1,len(lines)) if lines[i] == indent+')')
    return [line.strip() for line in lines[start:end+1]]
try:
    stackup_changed = stackup_text(run/'input.kicad_pcb') != stackup_text(board)
except (OSError, StopIteration):
    stackup_changed = 'unreadable; manual review required'
summary = {'mode':mode, 'source_commit':revision, 'router_exit_code':router_code, 'initial_full_joins':736,
           'validation_command_failures':[k for k,v in checks.items() if v['exit_code']!=0],
           'changed_protected_files':changed_protected, 'changed_project_or_rules':changed_rules, 'stackup_text_changed':stackup_changed,
           'raw_project':'project/', 'refilled_check_project':'checked-project/', 'acceptance':'REVIEW REQUIRED; no automatic transfer'}
if (run/'verification.json').exists():
    v=json.loads((run/'verification.json').read_text())
    baseline=json.loads(gitfile(prefix+'/placement-verification.json'))
    summary.update(final_full_joins=v['joins'],parity=v['parity'],
        increased_DRC_counts={k:n-baseline['violations'].get(k,0) for k,n in v['violations'].items() if n>baseline['violations'].get(k,0)},
        drill_in_paste_count=len(v['drill_in_paste']),filled_or_capped_count=len(v['filled_or_capped']),
        inner_non_ground_track_count=len(v['inner_non_ground_tracks']))
save('summary.json',summary)
save('state.json',{'state':'prepared-only' if mode=='prepare' else 'complete', 'router_exit_code':router_code, 'review_required':True})
print(json.dumps(summary,indent=2),flush=True)
print('Retained results:',run,flush=True)
# Completion is not a fabrication pass; all findings remain in the reports.
sys.exit(1 if summary['validation_command_failures'] or changed_protected else (0 if mode=='prepare' or router_code==0 else 2))
PY
