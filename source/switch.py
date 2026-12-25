"""BMW M5 (F90) on the Ocelot Jugular, with its own wheels and BMW caps.  python switch.py check | install | remove
Refuses while the game or launcher runs, or if it finds a file it does not know. Needs the BMW M2 v9 to be installed (three files are shared).
To switch the M2 to another version, remove the M5 first."""
import json,os,hashlib,subprocess,sys,shutil
from pathlib import Path
here=Path(__file__).resolve().parent;V=Path(os.environ.get('M5_TEST_VODKA') or Path(os.environ['LOCALAPPDATA'])/'VODKA');live=V/'mods/stream/m5_jugular'
if sys.argv[1:] not in (['check'],['install'],['remove']):raise SystemExit('Choose check, install or remove')
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else None
K=json.loads((here/'package.json').read_text());own,shared=K['own'],K['shared']
OLD=json.loads((here/'older-builds.json').read_text()) if (here/'older-builds.json').is_file() else {}
M2=here.parent/'M2-F87-Cypher/v9-2026-12-25/install'
def idle():
    ps=Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
    test="$ErrorActionPreference='Stop'; if (Get-Process | Where-Object { $_.ProcessName -in 'vodka','vodka-launcher','larp','game_scarlett_master' }) {exit 2}"
    rc=subprocess.run([ps,'-NoProfile','-NonInteractive','-Command',test]).returncode
    if rc:raise SystemExit('Close the game and the VODKA launcher first.' if rc==2 else 'Could not check whether the game is running.')
def put(src,dst,h):
    dst.parent.mkdir(parents=True,exist_ok=True);t=dst.with_name(dst.name+'.part');shutil.copyfile(src,t)
    if sha(t)!=h:t.unlink();raise SystemExit('Copy failed: '+dst.name)
    os.replace(t,dst)
if not (V/'mods/stream').is_dir():raise SystemExit('VODKA not found: '+str(V))
for x in list(own.values())+list(shared.values()):
    if sha(here/x['file'])!=x['sha256']:raise SystemExit('Package file changed: '+x['file'])
for d,x in shared.items():
    if sha(M2/d)!=x['m2']:raise SystemExit('The M2 original is missing: '+d)
names={Path(d).name.lower() for d in own}
others=[p for p in (V/'mods/stream').rglob('*') if p.name.lower() in names and p.parent!=live]
if others:raise SystemExit('Another mod already replaces this: '+', '.join(map(str,others)))
strange=[p.name for p in live.iterdir() if 'mods/stream/m5_jugular/'+p.name not in own and sha(p) not in OLD.get('mods/stream/m5_jugular/'+p.name,[])] if live.is_dir() else []
if strange:raise SystemExit('Unknown files in m5_jugular: '+', '.join(strange))
for d,x in own.items():
    if (V/d).is_file() and sha(V/d) not in [x['sha256']]+OLD.get(d,[]):print('note: an older or other build of',Path(d).name,'is in place')
bad=[d for d,x in shared.items() if sha(V/d) not in [x['sha256'],x['m2']]+OLD.get(d,[])]
if bad:raise SystemExit('The M2 v9 is not installed as expected, nothing changed: '+', '.join(bad))
n=sum(sha(V/d)==x['sha256'] for d,x in {**own,**shared}.items());print('Package files OK.','Installed.' if n==len(own)+len(shared) else 'Not installed.' if not live.is_dir() and not n else 'Installed, but another build or incomplete.')
if sys.argv[1]=='check':sys.exit(0)
if not os.environ.get('M5_TEST_VODKA'):idle()
for p in (list(live.iterdir()) if live.is_dir() else []):
    d='mods/stream/m5_jugular/'+p.name
    if d not in own and sha(p) in OLD.get(d,[]):p.unlink();print('took away a file of an earlier build:',p.name)
if sys.argv[1]=='install':
    for d,x in {**own,**shared}.items():put(here/x['file'],V/d,x['sha256'])
    print('Installed. Every Jugular is now the M5.')
else:
    for d,x in shared.items():put(M2/d,V/d,x['m2'])
    for d in own:
        if (V/d).is_file():(V/d).unlink()
    if live.is_dir():live.rmdir()
    print('Removed. The normal Jugular is back, the M2 is as it was.')
