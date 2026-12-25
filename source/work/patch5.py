p='converter/Room.cs';s=open(p,encoding='utf8').read()
a=s.index('   // painted edges that look into a wheel arch are black');b=s.index(' log("front wheel room: "')
s=s[:a]+'  '+s[b:]
assert s.count('Edge = 0.147f')==1
s=s.replace('Edge = 0.147f','Edge = 0.072f')
open(p,'w',encoding='utf8').write(s)
