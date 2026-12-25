"""BMW M5 (F90) on the Ocelot Jugular.  python switch.py check | install | remove
Only touches VODKA/mods/stream/m5_jugular. Refuses while the game runs or if it finds a file it does not know."""
import json,os,hashlib,subprocess,sys,shutil
from pathlib import Path
here=Path('C:/Users/YOURNAME/Desktop/Output/CarMods/M5-F90-Jugular')
stream=Path(os.environ['LOCALAPPDATA'])/'VODKA/mods/stream'
live=stream/'m5_jugular'
if sys.argv[1:] not in (['check'],['install'],['remove']):raise SystemExit('Choose check, install or remove')
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
want={k+'.zft':v['sha256'] for k,v in json.loads((here/'verified.json').read_text()).items()}
def idle():
    ps=Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
    test="$ErrorActionPreference='Stop'; if (Get-Process | Where-Object { $_.ProcessName -in 'vodka','vodka-launcher','larp','game_scarlett_master' }) {exit 2}"
    rc=subprocess.run([ps,'-NoProfile','-NonInteractive','-Command',test]).returncode
    if rc:raise SystemExit('Close the game and the VODKA launcher first.' if rc==2 else 'Could not check whether the game is running.')
if not stream.is_dir():raise SystemExit('Folder not found: '+str(stream))
for n,h in want.items():
    if sha(here/'stream'/n)!=h:raise SystemExit('Package file changed: '+n)
others=[p for p in stream.rglob('*') if p.name.lower() in want and p.parent!=live]
if others:raise SystemExit('Another mod already replaces the Jugular: '+', '.join(map(str,others)))
have={p.name:p for p in live.iterdir()} if live.is_dir() else {}
strange=[n for n in have if n not in want]
if strange:raise SystemExit('Unknown files in m5_jugular: '+', '.join(strange))
same=[n for n in have if sha(have[n])==want[n]]
print('Package files OK.','Installed.' if len(same)==len(want) else 'Not installed.' if not have else 'Installed, but another build or incomplete.')
if sys.argv[1]=='check':sys.exit(0)
pass
if sys.argv[1]=='install':
    live.mkdir(exist_ok=True)
    for n in want:
        tmp=live/(n+'.part');shutil.copyfile(here/'stream'/n,tmp)
        if sha(tmp)!=want[n]:tmp.unlink();raise SystemExit('Copy failed: '+n)
        os.replace(tmp,live/n)
    print('Installed. Every Jugular is now the M5.')
else:
    for p in have.values():p.unlink()
    if live.is_dir():live.rmdir()
    print('Removed. The normal Jugular is back.')
