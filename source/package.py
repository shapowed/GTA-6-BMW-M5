"""Lists every file of the mod with its checksum (package.json). Run after a rebuild and after checks/verify.py."""
import json,hashlib,struct
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
M2=json.loads((P.parent/'M2-F87-Cypher/v9-2026-12-25/manifest.json').read_text())
F={}
for n in('jugular.zft','jugular_hi.zft','jugular_mid.zft','vehicles_cars_sport.zmt'):F['mods/stream/m5_jugular/'+n]='stream/'+n
# rim_highend_006 is a stock rim no car uses; 'try' adds the lighter test wheels
import sys
for r in ['rim_highend_006']+(['rim_highend_%s'%x for x in('029','037')] if 'try' in sys.argv else []):
    for n in(r+'.zdr',r+'_mid.zdr',r+'_hi.zdr'):F['mods/stream/m5_jugular/'+n]='rims/out/'+n
# these three also belong to the M2: they are swapped for versions that hold both cars, and put back on removal
S={'cars/M2-F87-Cypher/car/a934010.bin':'rims/out/a934010.bin','cars/M2-F87-Cypher/car/9ae6010.bin':'rims/out/9ae6010.bin','mods/textures/M2-F87-Cypher/967355e5d465dca1.dgtex':'rims/tex/967355e5d465dca1.dgtex'}
v=json.loads((P/'verified.json').read_text())
for k,x in v.items():assert sha(P/'stream'/(k+'.zft'))==x['sha256'],k
b=(P/'rims/out/a934010.bin','rims')[0];assert b.stat().st_size==26083328 and (P/'rims/out/9ae6010.bin').stat().st_size==16252928
o={'own':{d:{'file':s,'sha256':sha(P/s)} for d,s in F.items()},'shared':{d:{'file':s,'sha256':sha(P/s),'m2':M2[d]} for d,s in S.items()}}
(P/'package.json').write_text(json.dumps(o,indent=1));print(len(o['own']),'own files,',len(o['shared']),'shared with the M2')
