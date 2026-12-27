// whales2human, 2026-12-27. Exploratory replay for T-4216. No raw records in this file.
// Run from this directory: node ending.mjs DATA > scores.json
// DATA contains roles.csv, dialogues.csv, coda-pairs.csv and S04/*.xls (see protocol).
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {join} from "node:path";
function read(name,expected){
 let b=readFileSync(join(process.argv[2],name));
 if(createHash("sha256").update(b).digest("hex")!==expected)throw Error("version "+name);
 return b
}
const may=`15784ddca7b91745fc18204481eb48410d364f66e43b768788277e747941fc4d sw140a_Coda_15.xls
2706d776de13d96da97ee740bcd3835fe5beb38d862cb53ce70e3f7814e99c09 sw140a_Coda_16.xls
6f1d46f0f1c9fdb0e351cfe2397b695cb4eef59f841145fb0ec354fbd24a9ae0 sw140a_Coda_2.xls
33da37776372256681f604c07197713effae2187f12f1e7aa7e27669531f08c0 sw140a_Coda_3.xls
ac9e9fbd375c9e52836d6a4c971794310a75b3101588da27c0eb004866442512 sw140b_Coda_11.xls
ceaf06b8b3a91579ed3f82c0a7aa2478158b92882cfdb77e980e678fba4753f6 sw140b_Coda_12.xls
e6c378b5e38d76c603a0938629b594040564942d2ed6ab181e2c847d69cfc05f sw140b_Coda_13.xls
202685478b3028b7de649b37c40ea595c69bc9f3ffc5ce5ccafa961fcdfcfb59 sw140b_Coda_14.xls
2a489f2ffd3d7c7cb9cd58c4973347c8ffc4e1fcac8d5d63cb8699febf0cd7cb sw140b_Coda_25.xls
d815977baef3ef9188bb48fe00b18faf7f55e48969c7df3a00e435a2b74b890e sw140b_Coda_27.xls
ea0dc60ee4b7b4c99c66fd92fc9e166a80f58326d418fb3f6a83e67fad9b3334 sw140b_Coda_28.xls
480c75a6a37796fc1f4ede3a37cc95b003dde97c8de1c3ed39c2dd5e3b09f270 sw140b_Coda_30.xls
dc1d9d3b57d408efe42f9a1a0166d003d8ddbf2009fa1dbd5669bf4b84743099 sw140b_Coda_31.xls
1b238fe91bf3a1a8283dc4af18018e002692bc546a51d1278ae57f08decf554e sw140b_Coda_33.xls
40412697bf46928b7ecb5cc3ab13b7c0ec585fb646d35cce6a141e576279b1aa sw140b_Coda_36.xls
312d0363be08e24528375dfeb9c7c620e017eec8f29267c594822c17a3fca60b sw140b_Coda_38.xls
035ddd32df5504bf6a442b4b94acb31897685464c0fb4781d4ceeae3a75c5c0f sw140b_Coda_7.xls
7263c83497bd7abcc43e18b2168ff41ffb65956d2aaed56769ca7c6b4642f0d2 sw140b_Coda_8.xls
b33de8a882c1676fdfd52422abcb0bf4dee08293e42806aa3c205ee3e6043ae3 sw143a_Coda_1.xls
40c31b7ea8861c0380782aff18b457d0c8d36804085c73bc64be97ddd9f31ec6 sw143a_Coda_2.xls
77c141dbb3587a5c688997f8d80420a5bec83d62d8b91107b55234b635c8badb sw143a_Coda_3.xls
718bc0f670728dedad385c03e156b3ee665deb4596c8f8dcb494ce5d26bd328e sw143a_Coda_4.xls
c0f11e38cabe3a80a0cc4d79b4f3b251201a2190f2d0f14026781e87b70087d6 sw143a_Coda_5.xls
b53b65ebefc59aa2aef8a3d751fe143090e1ce641b611dc8266601303eda35b8 sw143a_Coda_6.xls
5adf065b6c90102085e2688296f3b35149ba02d08aed77c92e11885da012e4f2 sw143a_Coda_7.xls
db693ab7ae36c3b1f634ae1a51ef20765f83a66f473e227c8de7f9bd56a7b7ff sw143a_Coda_8.xls
8cc3a8962a9965972e1c660634d9cee756c696486c0295804a030c5923f5e85e sw143a_Coda_9.xls`;
const input={
 S19A:read("roles.csv","17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856").toString("utf8"),
 S01:read("dialogues.csv","1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2").toString("utf8"),
 S04:Object.fromEntries(may.split("\n").map(s=>{
  const [hash,file]=s.split(" ");return [file,read("S04/"+file,hash)]
 }))
};
const pairtext=read("coda-pairs.csv","61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b").toString("utf8");
function csv(s){
 const lines=s.trimEnd().split(/\r?\n/), names=lines.shift().split(",");
 return lines.map((line,i)=>{
  const cells=[]; let q=false,x="";
  for(let j=0;j<line.length;j++){
   let c=line[j];
   if(c=='"'){if(q&&line[j+1]=='"'){x+=c;j++}else q=!q}
   else if(c==","&&!q){cells.push(x);x=""}else x+=c
  }
  cells.push(x);
  if(q||cells.length!==names.length)throw Error("shape "+(i+2));
  return Object.fromEntries([["row",i+2],...names.map((k,j)=>[k,cells[j]])])
 })
}

function xls(u) {
 // Numeric cells on worksheet 1 of the 27 pinned BIFF8 workbooks only.
 const v=new DataView(u.buffer,u.byteOffset,u.byteLength);
 const get=i=>v.getInt32(i,true), sect=1<<v.getUint16(30,true);
 const fat=[];
 for(let i=0;i<get(44);i++){
  const addr=(get(76+4*i)+1)*sect;
  for(let j=0;j<sect;j+=4)fat.push(get(addr+j));
 }
 function chain(i){
  let blocks=[];
  while(i>=0){
   if(blocks.length>fat.length)throw Error("bad chain");
   blocks.push(u.subarray((i+1)*sect,(i+2)*sect));i=fat[i];
  }
  let out=new Uint8Array(blocks.length*sect);
  blocks.forEach((a,j)=>out.set(a,sect*j));return out
 }
 let dir=chain(get(48)),dv=new DataView(dir.buffer),book;
 for(let i=0;i<dir.length;i+=128){
  let name=String.fromCharCode(...dir.slice(i,i+64).filter(x=>x));
  if(name==="Workbook"||name==="Book")book=chain(dv.getUint32(i+116,true));
 }
 const x=new DataView(book.buffer),U=i=>x.getUint16(i,true);
 let off=0,cells=[],seen=false;
 function rk(i){
  let t=x.getInt32(i,true), tmp=new DataView(new ArrayBuffer(8));
  tmp.setInt32(0,t&~3);
  return (t&2?t>>2:tmp.getFloat64(0))/(t&1?100:1)
 }
 while(off+4<=book.length){
  let id=U(off),n=U(off+2),p=off+4;off=p+n;
  if(id===0x809&&U(p+2)===16)seen=true;
  if(!seen)continue;
  if(id===10)break;
  if(![0x203,0x27e,0xbd,0xfd,0x6].includes(id))continue;
  let row=U(p),col=U(p+2),a=cells[row]??=[];
  if(id===0x203||id===6)a[col]=x.getFloat64(p+6,true);
  if(id===0x27e)a[col]=rk(p+6);
  if(id===0xbd)for(let j=p+6;j<off-2;j+=6)a[col++]=rk(j);
  if(id===0xfd)a[col]="string";
 }
 if(!seen)throw Error("no sheet");
 return cells
}

const tags="106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a".split(" ");
const group=d=>({"085a":"078a","097a":"091a","133a":"114b"})[d]||d;
const mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
const med=a=>{let v=a.slice().sort((x,y)=>x-y);return (v[v.length>>1]+v[(v.length-1)>>1])/2};
const unique=a=>[...new Set(a)];
const us=t=>Math.round(t*1e6);
function catalogue(data,source){
 let out=[], total=0, blank=0;
 if(source==="S04"){
  for(let [filename,bytes] of Object.entries(data)){
   let day=filename.slice(2,5);
   xls(bytes).forEach((r,i)=>{
    if(!i)return;
    total++;
    if(![0,1].includes(r[1])){blank++;return}
    if(!Number.isInteger(r[0])||r[0]<1)throw Error(filename);
    let c=Array.from({length:r[0]},(_,j)=>us(r[4+j]));
    out.push({day,file:filename,id:i+1,own:r[1],c,t:c[0]})
   })
  }
 }else{
  for(let r of csv(data)){
   total++;
   let day=r.REC.slice(2,6);
   if(!tags.includes(day)||!(+r.Whale>0))continue;
   let t=+r.TsTo,c=[us(t)];
   for(let j=1;j<+r.nClicks;j++){
    let value=r["ICI"+j];t+=value?Number(value):NaN;c.push(us(t))
   }
   let file=r.REC+"/"+(r.Bout||"")+"/"+(day==="091a"&&c[0]>=6432e6);
   out.push({day,file,id:r.row,own:+(+r.Whale===1),c,t:c[0]})
  }
 }
 out.sort((a,b)=>a.t-b.t||a.id-b.id);
 return {source,total,blank,out}
}
function make(cat,pairs,guard=2000,drop=false,cut=false){
 const dup=new Set();
 for(let p of pairs)if(p.table===(cat.source==="S01"?"dialogues":cat.source)){
  dup.add(+p.line);dup.add(+p.other_line)
 }
 let rows=[],stats={total:cat.total,blank:cat.blank,selected:cat.out.length,
  role:0,opening:0,shared:0,duplicate:0,tail:0};
 for(let target of cat.out){
  if(!target.own)continue;
  stats.role++;
  let {t,c,day,file,id}=target, now=c[2];
  let a=(c[1]-t)/1000,b=(now-c[1])/1000;
  if(!(a>=15&&a<=600&&b>=15&&b<=600)){stats.opening++;continue}
  let v=cat.out.filter(r=>r!==target&&r.file===file&&r.t<=now);
  if(cut)v=v.map(r=>({...r,c:r.c.filter(x=>x<=now)}));
  if(v.some(r=>r.c.some(x=>x<=now&&c.slice(0,3).some(y=>Math.abs(y-x)<=guard)))){
   stats.shared++;continue
  }
  if(drop&&dup.has(id)){stats.duplicate++;continue}
  let u=Math.log(a),w=Math.log(b),x=[u,w,u*u,w*w,u*w,a+b];
  let hist=[],long=0,extra=0;
  for(let own of [1,0]){
   let h=v.filter(r=>r.own===own&&r.t>=t-1e7&&r.t<t);
   x.push(h.length,h.length?(t-h.at(-1).t)/1e6:10);
   let prev=h.filter(r=>r.t<t-15e5).at(-1);
   const dur=r=>(r.c.filter(z=>z<=r.t+15e5).at(-1)-r.t)/1000;
   hist.push(prev?1:0,prev?dur(prev):0);
   if(!own&&prev){
    let before=v.filter(r=>!r.own&&r.t>=t-6e7&&r.t<prev.t);
    if(before.length>=2){extra=1;long=+(dur(prev)-med(before.map(dur))>=100)}
   }
  }
  let end=now-50000;
  let entry=+v.some(r=>!r.own&&r.t>=t&&r.t<=end);
  let fake=+v.some(r=>!r.own&&r.t>=2*t-end&&r.t<t);
  let X=[...x,...hist.slice(0,2),entry,...hist.slice(2),fake];
  if(!X.every(Number.isFinite))throw Error("feature");
  if(c.some((z,j)=>!Number.isFinite(z)||(j&&z<=c[j-1]))){stats.tail++;continue}
  let y=Math.min(1000,(c.at(-1)-now)/1000);
  rows.push({day,file,id,X,y,entry,long,extra})
 }
 return {stats,rows}
}

function solve(A,b){
 let n=b.length;
 for(let i=0;i<n;i++){
  if(!(A[i][i]>0))throw Error("not positive definite");
  for(let k=i+1;k<n;k++){
   let m=A[k][i]/A[i][i];
   for(let j=i;j<n;j++)A[k][j]-=m*A[i][j];
   b[k]-=m*b[i]
  }
 }
 for(let i=n-1;i>=0;i--){
  for(let j=i+1;j<n;j++)b[i]-=A[i][j]*b[j];
  b[i]/=A[i][i]
 }
 return b
}
const range=n=>Array.from({length:n},(_,j)=>j);
const cols=[range(10),range(12),range(13),range(15),[...range(12),15]];
const clamp=y=>Math.min(1000,Math.max(0,y));
function fit(rows,C){
 let mu=C.map(i=>mean(rows.map(r=>r.X[i]))),my=mean(rows.map(r=>r.y));
 let s=C.map((k,i)=>Math.sqrt(mean(rows.map(r=>(r.X[k]-mu[i])**2)))||1);
 let A=C.map((_,i)=>C.map((_,j)=>i===j?10:0)),b=C.map(()=>0);
 for(let r of rows){
  let z=C.map((k,i)=>(r.X[k]-mu[i])/s[i]);
  for(let i=0;i<C.length;i++){
   b[i]+=z[i]*(r.y-my);
   for(let j=0;j<C.length;j++)A[i][j]+=z[i]*z[j]
  }
 }
 let beta=solve(A,b).map((v,i)=>v/s[i]);
 return {beta,predict:r=>clamp(my+C.reduce((v,k,i)=>v+beta[i]*(r.X[k]-mu[i]),0))}
}
function forecast(train,test=null,engine=fit){
 let results=[];
 for(let day of unique((test||train).map(r=>r.day)).sort()){
  let learn=test?train:train.filter(r=>group(r.day)!==group(day));
  let f=cols.map(c=>engine(learn,c));
  for(let r of (test||train).filter(r=>r.day===day)){
   let p=f.map(m=>m.predict(r));p.push(clamp(p[3]-50));
   results.push({...r,p,coef:f[2].beta[12]})
  }
 }
 return results
}
function table(results){
 const pairs={entry:[1,2],self:[0,1],other:[2,3],comp:[3,5],placebo:[1,4],
   exposed:[1,2],selfKnown:[0,1],otherKnown:[2,3],reverseComp:[3,6]};
 let out={};
 for(let [key,[b,m]] of Object.entries(pairs)){
  let subset=results.filter(r=>({comp:r.long,exposed:r.entry,
   selfKnown:r.X[10],otherKnown:r.X[13],reverseComp:r.long})[key]??true);
  let daily=unique(subset.map(r=>r.day)).sort().map(d=>{
   let q=subset.filter(r=>r.day===d);
   let mae=j=>mean(q.map(r=>Math.abs(r.y-(j===6?clamp(r.p[3]+50):r.p[j]))));
   return {d,n:q.length,base:mae(b),full:mae(m),gain:mae(b)-mae(m),beta:q[0].coef}
  });
  if(!daily.length)continue;
  let by=k=>mean(daily.map(x=>x[k]));
  let groups=unique(daily.map(x=>group(x.d)));
  let sums=groups.map(g=>daily.filter(x=>group(x.d)===g).reduce((s,v)=>s+v.gain,0)/daily.length);
  let tail=[0];for(let v of sums)tail=tail.flatMap(t=>[t-v,t+v]);
  out[key]={n:subset.length,days:daily.length,groups:groups.length,
   wins:daily.filter(x=>x.gain>1e-9).length,base:by('base'),full:by('full'),gain:by('gain'),
   p:tail.filter(x=>x>=by('gain')-1e-9).length/tail.length,coef:by("beta"),daily}
 }
 return out
}

const cats=Object.fromEntries(Object.keys(input).map(k=>[k,catalogue(input[k],k)]));
const pairs=csv(pairtext);
function panels(guard=2000,drop=false,cut=false){
 let r={};for(let k in cats)r[k]=make(cats[k],pairs,guard,drop,cut);
 return r
}
function test(P){
 let a=P.S19A.rows,b=P.S01.rows,c=P.S04.rows;
 return {A:table(forecast(a)),B:table(forecast(b)),M:table(forecast(a,c))}
}
function omit(a){
 let out={};
 for(let g of unique(a.map(r=>group(r.day)))){
  let rest=a.filter(r=>group(r.day)!==g);
  let fit=table(forecast(rest));
  out[g]=Object.fromEntries(Object.entries(fit).map(([k,x])=>[k,x.gain]))
 }
 return out
}

function richer(rows,cat){
 let out=[];
 for(let r of rows){
  let t=cat.out.find(a=>a.file===r.file&&a.id===r.id).t;
  let h=cat.out.filter(a=>a.file===r.file&&a.own&&a.t>=t-1e7&&a.t<t-15e5);
  if(h.length<2)continue;
  let z=h.map(a=>(a.c.filter(v=>v<=a.t+15e5).at(-1)-a.t)/1000);
  if(r.X[11]!==z.at(-1))throw Error("last");
  out.push({...r,X:[...r.X,z.at(-2),med(z),med(z.slice(0,-1))]})
 }
 return out
}
function posthoc(train,test=null){
 let rows=test||train, days=unique(rows.map(r=>r.day)), details=[];
 let metrics={base:[],last:[],previous:[],allMedian:[],older:[],both:[],copy:[]};
 let batches=new Map(), assigned=new Map();
 for(let day of days){
  let learn=test?train:train.filter(r=>group(r.day)!==group(day));
  let fs=[[],[11],[16],[17],[18],[18,11]].map(x=>fit(learn,[...range(10),...x]));
  let part=rows.filter(r=>r.day===day),daily={};
  for(let [i,key] of Object.keys(metrics).entries()){
   daily[key]=mean(part.map(r=>Math.abs(r.y-(key==="copy"?clamp(r.X[11]-r.X[5]):fs[i].predict(r)))));
   metrics[key].push(daily[key])
  }
  details.push({day,n:part.length,...daily});
  for(let r of part)assigned.set(r,{d:1/(days.length*part.length),m:fs[1]})
 }
 for(let r of rows){
  if(!batches.has(r.file))batches.set(r.file,[]);
  batches.get(r.file).push(r)
 }
 let seed=3945;
 const rand=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return (seed>>>0)/4294967296};
 let losses=range(999).map(()=>{
  let loss=0;
  for(let v of batches.values()){
   let offset=Math.floor(rand()*v.length);
   for(let i=0;i<v.length;i++){
    let r=v[i],{m,d}=assigned.get(r),X=r.X.slice();
    X[11]=v[(i+offset)%v.length].X[11];
    loss+=d*Math.abs(m.predict({X})-r.y);
   }
  }
  return loss
 });
 return {n:rows.length,days:days.length,blocks:batches.size,
  movable:[...batches.values()].filter(v=>unique(v.map(r=>r.X[11])).length>1).reduce((t,v)=>t+v.length,0),
  scores:Object.fromEntries(Object.entries(metrics).map(([k,v])=>[k,mean(v)])),
  shifted:mean(losses),tail:(1+losses.filter(v=>v<=mean(metrics.last)+1e-9).length)/1000,details}
}
function extra(P){
 let a=richer(P.S19A.rows,cats.S19A),b=richer(P.S01.rows,cats.S01),c=richer(P.S04.rows,cats.S04);
 return [posthoc(a),posthoc(b),posthoc(a,c)]
}

function copyTest(P){
 function compare(rows,idx){
  if(!rows.length)return null;
  let daily=unique(rows.map(r=>r.day)).sort().map(day=>{
   let part=rows.filter(r=>r.day===day);
   let loss=i=>mean(part.map(r=>Math.abs(r.y-clamp(r.X[i]-r.X[5]))));
   return {day,n:part.length,loss:idx.map(loss)}
  });
  let means=idx.map((_,j)=>mean(daily.map(r=>r.loss[j])));
  let diff=r=>r.loss.at(-1)-r.loss[0],g=unique(daily.map(r=>group(r.day)));
  let a=[0],del=[];
  for(let k of g){
   let v=daily.filter(r=>group(r.day)===k).reduce((s,r)=>s+diff(r),0);
   a=a.flatMap(t=>[t+v,t-v]);
   del.push(mean(daily.filter(r=>group(r.day)!==k).map(diff)))
  }
  let gain=mean(daily.map(diff));
  return {n:rows.length,means,gain,wins:daily.filter(r=>diff(r)>0).length,
   lo:Math.min(...del),hi:Math.max(...del),p:a.filter(t=>t>=daily.length*gain-1e-9).length/a.length,daily}
 }
 let out={};
 for(let k of Object.keys(P)){
  let a=P[k].rows,b=richer(a,cats[k]);
  let change=b.filter(r=>Math.abs(r.X[11]-r.X[16])>=100);
  let codes=[11,16,17,18];
  out[k]={all:compare(b,codes),switch:compare(change,codes),
   latest:compare(change.filter(r=>r.X[7]>1.5),codes),
   other:compare(a.filter(r=>r.X[10]&&r.X[13]),[11,14])}
 }
 return out
}

// Check the features and outcomes directly, visiting earlier annotations backwards.
function check(k,source,output){
 let byfile=new Map();
 function insert(key,n,role,click){
  if(!byfile.has(key))byfile.set(key,[]);
  byfile.get(key).push({n,role,click,start:click[0]})
 }
 if(k==="S04"){
  for(let f in source)xls(source[f]).forEach((r,i)=>{
   if(i>0&&Number.isInteger(r[1]))insert(f,i+1,r[1],r.slice(4,r[0]+4).map(t=>Math.round(1e6*t)))
  })
 }else{
  let lines=source.trim().split(/\r?\n/);
  let keys=lines[0].split(",");
  for(let i=1;i<lines.length;i++){
   let fields=lines[i].replace(/"(?:[^"]|"")*"/g,'_').split(",");
   const get=name=>fields[keys.indexOf(name)];
   let rec=get("REC"),day=rec.substr(2,4);
   if(!tags.includes(day))continue;
   let t=Number(get("TsTo")),c=[Math.round(1e6*t)];
   for(let j=1;j<Number(get("nClicks"));j++){
    t+=parseFloat(get("ICI"+j));c.push(Math.round(t*1e6))
   }
   let key=[rec,get("Bout")||"",day==="091a"&&t>=6432&&c[0]>=6432e6].join("/");
   insert(key,i+1,Number(get("Whale"))===1?1:0,c)
  }
 }
 let count=0,max=0,disjoint={},pool={},prior=new Map();
 const ref=new Map(output.map(r=>[r.file+"|"+r.id,r]));
 for(let [key,unit] of byfile){
  unit.sort((a,b)=>b.start-a.start||b.n-a.n);
  outer:for(let o of unit.slice().reverse()){
   let C=o.click,T=o.start,i1=C[1]-T,i2=C[2]-C[1];
   if(!o.role||C.length<3||Math.min(i1,i2)<15000||Math.max(i1,i2)>600000)continue;
   for(let j=1;j<C.length;j++)if(!(C[j]>C[j-1]))continue outer;
   let h=[[],[]],ten=[[],[]],yes=0,fake=0;
   for(let r of unit){
    if(r===o)continue;
    for(let t of r.click)if(t<=C[2])
     for(let j=0;j<3;j++)if(t>=C[j]-2000&&t<=C[j]+2000)continue outer;
    let lag=T-r.start;
    if(!r.role){
     let len=i1+i2-50000;
     if(lag<=0&&lag>=-len)yes=1;
     if(lag>0&&lag<=len)fake=1;
    }
    if(lag>0&&lag<=1e7)ten[r.role].push(lag/1e6);
    if(lag>15e5&&lag<=6e7){
     let last=0;
     for(let c of r.click)if(c-r.start<=15e5)last=c-r.start;
     h[r.role].push({t:r.start,lag,d:last/1000})
    }
   }
   let r=ref.get(key+"|"+o.n);
   if(!r)throw Error("missing row "+key+" "+o.n);
   let y=Math.min((C[C.length-1]-C[2])/1000,1000);
   let a=Math.log(i1/1000),b=Math.log(i2/1000);
   let X=[a,b,a**2,b**2,a*b,(i1+i2)/1000];
   for(let j of [1,0])X.push(ten[j].length,ten[j][0]??10);
   let mine=h[1].filter(z=>z.lag<=1e7),his=h[0].filter(z=>z.lag<=1e7);
   X.push(+!!mine.length,mine[0]?.d||0,yes,+!!his.length,his[0]?.d||0,fake);
   let old=his.length?h[0].filter(z=>z.t<his[0].t).map(z=>z.d):[];
   let long=+(old.length>=2&&his[0].d>=med(old)+100);
   max=Math.max(max,Math.abs(long-r.long),Math.abs(r.y-y),...X.map((x,j)=>Math.abs(x-r.X[j])));
   count++;
   const err=d=>Math.abs(Math.max(0,Math.min(1e6,Math.round(d*1000)-i1-i2))-Math.round(y*1000))/1000;
   function record(label,ds){
    let q={d:r.day,loss:ds.map(err)};
    (pool[label]??=[]).push(q);
    let id=key+"|"+label;
    if(T-(prior.get(id)??-Infinity)>13e6){
     prior.set(id,T);(disjoint[label]??=[]).push(q)
    }
   }
   if(mine.length>1){
    let ds=[mine[0].d,mine[1].d,med(mine.slice(1).map(z=>z.d))];
    record("own",ds);
    if(Math.abs(ds[0]-ds[1])>=100)record("change",ds)
   }
   if(mine.length&&his.length)record("other",[mine[0].d,his[0].d])
  }
 }
 function stats(m){
  let out={};
  for(let label in m){
   let rows=m[label],days=unique(rows.map(r=>r.d));
   let per=days.map(d=>rows.filter(r=>r.d===d));
   out[label]={n:rows.length,days:days.length,
    date:rows[0].loss.map((_,j)=>mean(per.map(a=>mean(a.map(z=>z.loss[j]))))),
    pooled:rows[0].loss.map((_,j)=>mean(rows.map(r=>r.loss[j])))}
  }
  return out
 }
 if(count!==output.length||!(max<1e-8))throw Error("Mismatch "+count+" "+output.length+" "+max);
 return {count,max,full:stats(pool),spaced:stats(disjoint)}
}

function qr(rows,C){
 // Different solver. Modified Gram-Schmidt on augmented, centered columns.
 let N=rows.length,p=C.length,mu=C.map(i=>mean(rows.map(r=>r.X[i])));
 let scale=[],Q=[],R=range(p).map(()=>Array(p).fill(0));
 let y=mean(rows.map(r=>r.y));
 function dot(a,b){let s=0;for(let t=0;t<a.length;t++)s+=a[t]*b[t];return s}
 for(let i=0;i<p;i++){
  let a=rows.map(r=>r.X[C[i]]-mu[i]),sd=Math.sqrt(dot(a,a)/N)||1;
  scale.push(sd);a=a.map(v=>v/sd).concat(range(p).map(j=>i===j?Math.sqrt(10):0));
  for(let j=0;j<i;j++){
   R[j][i]=dot(a,Q[j]);
   for(let t=0;t<a.length;t++)a[t]-=R[j][i]*Q[j][t]
  }
  R[i][i]=Math.sqrt(dot(a,a));Q.push(a.map(x=>x/R[i][i]))
 }
 let v=rows.map(r=>r.y-y).concat(Array(p).fill(0)),b=Q.map(q=>dot(q,v));
 for(let i=p-1;i>=0;i--){
  b[i]/=R[i][i];for(let j=0;j<i;j++)b[j]-=R[j][i]*b[i]
 }
 return {beta:b.map((z,i)=>z/scale[i]),predict:r=>clamp(y+dot(b,C.map((k,i)=>(r.X[k]-mu[i])/scale[i])))}
}
function verify(P){
 let all=[];
 for(let k in P){
  let x=k==="S04"?P.S19A.rows:P[k].rows,t=k==="S04"?P[k].rows:null;
  let a=forecast(x,t),b=forecast(x,t,qr);
  let max=Math.max(...a.flatMap((r,i)=>r.p.map((v,j)=>Math.abs(v-b[i].p[j]))));
  if(!(max<1e-6))throw Error("solver "+max);
  all.push(max)
 }
 return all
}
const primary=panels(),wide=panels(10000),dedup=panels(2000,true);
const assessed=test(primary);
if(JSON.stringify(assessed)!==JSON.stringify(test(panels(2000,false,true))))throw Error("clock");
const summary=P=>Object.fromEntries(Object.entries(P).map(([k,v])=>[k,v.stats]));
const replay={
 primary:assessed, wide:test(wide), dedup:test(dedup),
 samples:[primary,wide,dedup].map(summary),
 omissions:omit(primary.S19A.rows),
 checks:Object.keys(input).map(k=>check(k,input[k],primary[k].rows)),
 solverErrors:verify(primary),
 exploratory:extra(primary),
 copies:[primary,wide,dedup].map(copyTest)
};
console.log(JSON.stringify(replay,null,2));
