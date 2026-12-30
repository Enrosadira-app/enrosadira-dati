// Lettore dei dati Enrosadira per l'app: legge solo i byte del punto che serve (richiesta "Range"),
// e restituisce la stessa forma di Open-Meteo ({hourly:{time:[...], temperature_2m:[...], ...}}).
// Da collegare all'app solo dopo il confronto di prova.
const ED_BASE='https://enrosadira-app.github.io/enrosadira-dati/';
const ED_META={};
async function edMeta(m,base=ED_BASE){const c=ED_META[m];if(c&&Date.now()-c.at<10*6e4)return c.v;
 const r=await fetch(base+m+'/meta.json',{cache:'no-cache',signal:AbortSignal.timeout(12000)});if(!r.ok)throw new Error('meta '+r.status);const v=await r.json();ED_META[m]={at:Date.now(),v};return v}
async function edPezzo(url,da,n){const r=await fetch(url,{headers:{Range:`bytes=${da}-${da+n-1}`},signal:AbortSignal.timeout(15000)});
 if(r.status!=206&&r.status!=200)throw new Error('dati '+r.status);const b=await r.arrayBuffer();return r.status==206?b:b.slice(da,da+n)}
const edCella=(g,la,lo)=>{const i=Math.round((la-g.lat0)/g.dlat),j=Math.round((lo-g.lon0)/g.dlon);return i<0||j<0||i>=g.ny||j>=g.nx?null:[i,j]};
// tutte le variabili di un punto; quota (m) facoltativa: corregge la temperatura come fa Open-Meteo (6,5 °C ogni 1000 m)
async function edPunto(m,la,lo,quota=null,base=ED_BASE){const M=await edMeta(m,base),g=M.punti,c=edCella(g,la,lo);if(!c)return null;
 const nv=g.vars.length,nt=M.tempi.length,b=new Int16Array(await edPezzo(base+m+'/punti.bin',((c[0]*g.nx+c[1])*nv*nt)*2,nv*nt*2));
 let zm=null;if(g.quota&&quota!=null){const q=new Int16Array(await edPezzo(base+m+'/quota.bin',(c[0]*g.nx+c[1])*2,2))[0];if(q!=g.mancante)zm=q}
 const h={time:M.tempi.slice()};g.vars.forEach((v,k)=>{if(!g.presenti.includes(v))return;const a=new Array(nt);for(let t=0;t<nt;t++){const x=b[k*nt+t];a[t]=x==g.mancante?null:x/g.scale[k]}
  if(zm!=null&&(v=='temperature_2m'||v=='dew_point_2m'))for(let t=0;t<nt;t++)if(a[t]!=null)a[t]=Math.round((a[t]+(zm-quota)*.0065)*10)/10;h[v]=a});
 return{hourly:h,corsa:M.corsa,fonte:M.fonte}}
// nuvole basse/medie/alte per tanti punti (strada del sole)
async function edStrada(m,pts,base=ED_BASE){const M=await edMeta(m,base),g=M.strada,nt=M.tempi.length;
 return Promise.all(pts.map(async([la,lo])=>{const c=edCella(g,la,lo);if(!c)return null;const b=new Uint8Array(await edPezzo(base+m+'/strada.bin',(c[0]*g.nx+c[1])*3*nt,3*nt));
  const h={time:M.tempi.slice()};g.vars.forEach((v,k)=>{h[v]=Array.from(b.subarray(k*nt,(k+1)*nt),x=>x==g.mancante?null:x)});return{hourly:h}}))}
if(typeof module!='undefined')module.exports={edMeta,edPunto,edStrada};
