"""python keep.py N   remembers the hashes of the package installed now (build N) so that switch.py may replace it; then makes the new package.json"""
import json,sys,subprocess
p=json.load(open('package.json'));json.dump(p,open('work/package.build%s.json'%sys.argv[1],'w'),indent=1);o=json.load(open('older-builds.json'))
for part in('own','shared'):
    for d,x in p[part].items():
        L=o.setdefault(d,[])
        if x['sha256'] not in L:L.append(x['sha256'])
json.dump(o,open('older-builds.json','w'),indent=1);subprocess.run([sys.executable,'package.py'],check=True)
