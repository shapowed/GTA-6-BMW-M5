// print the Jugular's row of OASIS's lamp index and its table's place in levels.rpf
const fs=require('fs'),path=require('path');const files=process.argv.slice(2);
globalThis.window=globalThis;globalThis.VW={compiler:{},native:{},io:{},vise:{}};
for(const f of files){try{(0,eval)(fs.readFileSync(f,'utf8'))}catch(e){console.error(f,e.message)}}
const L=VW.compiler.lampIndex;if(L){const r=L.cars.jugular;console.log(JSON.stringify({row:r,names:L.names,cat:L.catalogs[r[0]]}))}
