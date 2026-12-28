// whales2human, 2026-12-27. Rhythm retention after #4216. No raw records in this file.
// Save the plain text as retention.mjs (UTF-8). Run: node retention.mjs DATA > scores.json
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


const bins=[0,3,6,12,24,48], labels=["1","2","3","4","5","6","0-3","3-6","6-12","12-24","24-48"];
const range=n=>Array.from({length:n},(_,i)=>i);
const indexBy=(a,f)=>{
 const out=new Map();
 for(let x of a){let k=f(x);if(!out.has(k))out.set(k,[]);out.get(k).push(x)}
 return out
};
const avg=a=>a.length?mean(a):null;
const ratio=(a,b)=>Math.max(a,b)/Math.min(a,b);
function descriptor(r){
 const c=r.c,n=c.length,d=c[n-1]-c[0],t=c[0];
 function knot(q){
  let h=q*(n-1)/4,j=Math.floor(h);
  return ((c[j]-t)+(c[j+1]-c[j])*(h-j))/d
 }
 return {...r,n,d,end:c[n-1],q:[knot(1),knot(2),knot(3)]}
}
function form(a,b){
 let u=a.q,v=b.q;
 return (Math.abs(u[0]-v[0])+Math.abs(u[1]-v[1])+Math.abs(u[2]-v[2]))/3
}
function compare(a,b,strict=false){
 return +(ratio(a.d,b.d)<=(strict?1.1:1.2)+1e-12)+
        2*(form(a,b)<=(strict ? .03 : .05)+1e-12)
}
function build(source,guard=2000,drop=false,strict=false){
 let cat=catalogue(input[source],source);
 let dup=new Set();
 for(let r of csv(pairtext)){
  if(r.table===(source==="S01"?"dialogues":source)){
   dup.add(+r.line);dup.add(+r.other_line)
  }
 }
 let stats={source,raw:cat.total,noLabel:cat.blank,kept:cat.out.length,
  own:0,bad:0,shared:0,duplicate:0,valid:0,other:0,overlap:0,tooFar:0};
 let runs=[],files=indexBy(cat.out,r=>r.file);
 for(let [file,rows] of files){
  let last=null,run=null;
  for(let r of rows){
   let flag=r.c.length<3||r.c.some((x,j)=>!Number.isFinite(x)||(j>0&&
    (x-r.c[j-1]<15000||x-r.c[j-1]>600000)))?"bad":
    rows.some(s=>s!==r&&s.c.some(x=>r.c.some(y=>Math.abs(x-y)<=guard)))?"shared":
    drop&&dup.has(r.id)?"duplicate":"valid";
   r.valid=flag==="valid";
   if(!r.own){if(r.valid)stats.other++;continue}
   stats.own++;stats[flag]++;
   if(!r.valid){last=null;continue}
   if(last&&last.end>r.t){stats.overlap++;last=null}
   if(last&&r.t-last.t>12e6){stats.tooFar++;last=null}
   if(!last){run=[];runs.push(run)}
   last=descriptor(r);run.push(last)
  }
 }
 stats.runs=runs.length;stats.multiple=runs.filter(a=>a.length>1).length;
 return {runs,stats,files,strict}
}
function horizons(data){
 const days=unique(data.runs.map(a=>a[0].day)).sort();
 const blocks=[],pairs=[],counts=days.map(()=>range(11).map(()=>0));
 for(let v of data.runs){
  let n=v.length;if(n<2)continue;
  let day=days.indexOf(v[0].day),a=[];
  for(let i=0;i<n-1;i++){
   let seen=new Set();
   for(let j=i+1;j<n;j++){
    let dt=(v[j].t-v[i].t)/1e6;
    if(j-i>6&&dt>=48)break;
    let h=6+bins.findIndex(b=>b>dt)-1;
    let ix=[];
    if(j-i<=6)ix.push(j-i-1);
    if(h>=6&&!seen.has(h)){seen.add(h);ix.push(h)}
    for(let k of ix){
     let p={day,i,j,k,dt,lag:j-i};
     a.push(p);pairs.push(p);counts[day][k]++
    }
   }
  }
  let rel=v.map(x=>Uint8Array.from(v,y=>compare(x,y,data.strict)));
  blocks.push({n,v,a,rel,ix:range(n),bySize:[...indexBy(range(n),i=>v[i].n).values()]})
 }
 return {blocks,counts,days,pairs}
}
function evaluate(H,mode="free",N=1999){
 let seed=4216;
 function shuffle(ix,subset){
  for(let i=subset.length-1;i>0;i--){
   seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;
   let j=Math.floor((seed>>>0)*(i+1)/4294967296);
   let u=subset[i],v=subset[j],tmp=ix[u];ix[u]=ix[v];ix[v]=tmp
  }
 }
 let {blocks,counts,days,pairs}=H;
 let ids=range(11).map(k=>range(days.length).filter(i=>counts[i][k]));
 let denom=counts.map(row=>row.map((n,k)=>n*ids[k].length));
 for(let b of blocks){
  b.strata=mode==="fixed"?b.bySize:[range(b.n)];
  for(let p of b.a)p.w=1/denom[p.day][p.k]
 }
 let sums=counts.map(()=>new Float64Array(11)),obs=counts.map(()=>range(11).map(()=>[0,0,0,0]));
 let sim=[],observed;
 for(let step=0;step<=N;step++){
  let rates=new Float64Array(11);
  for(let b of blocks){
   let {ix,rel}=b;
   for(let i=0;i<ix.length;i++)ix[i]=i;
   if(step)for(let stratum of b.strata)shuffle(ix,stratum);
   for(let p of b.a){
    const link=rel[ix[p.i]];
    let retained=1;
    for(let j=p.i+1;j<=p.j;j++)if(link[ix[j]]!==3){retained=0;break}
    if(retained)rates[p.k]+=p.w;
    if(step){sums[p.day][p.k]+=retained}
    else {
     let x=link[ix[p.j]],a=obs[p.day][p.k];
     a[0]+=retained;a[1]+=(x===3);a[2]+=x&1;a[3]+=x>>1
    }
   }
  }
  if(step)sim.push(rates);else observed=rates
 }
 return labels.map((label,k)=>{
  let rows=pairs.filter(x=>x.k===k);
  let d=ids[k].map(i=>{
   let n=counts[i][k],v=obs[i][k],ref=N?sums[i][k]/(n*N):null;
   return {day:days[i],n,hits:v[0],unbroken:v[0]/n,end:v[1]/n,duration:v[2]/n,shape:v[3]/n,ref}
  });
  if(!d.length)return {label,n:0};
  let g=unique(d.map(x=>group(x.day)));
  let by=f=>mean(d.map(f));
  let del=g.map(key=>avg(d.filter(x=>group(x.day)!==key).map(x=>x.unbroken-x.ref)));
  let p=N?(1+sim.filter(t=>t[k]>=observed[k]-1e-9).length)/(N+1):null;
  let gain=by(r=>r.unbroken-r.ref);
  return {label,n:rows.length,hits:d.reduce((v,x)=>v+x.hits,0),days:d.length,groups:g.length,
   seconds:med(rows.map(p=>p.dt)),lag:med(rows.map(p=>p.lag)),
   rate:observed[k],end:by(r=>r.end),duration:by(r=>r.duration),shape:by(r=>r.shape),
   ref:N?by(r=>r.ref):null,gain:N?gain:null,p,lo:N&&g.length>1?Math.min(...del):null,
   hi:N&&g.length>1?Math.max(...del):null,
   pass:!!N&&rows.length>=50&&g.length>=7&&gain>=.05&&p<=.05/11&&Math.min(...del)>0,
   daily:d}
 })
}

function event(file,anchor,next) {
 let lo=anchor.end,hi=next.t;
 let marks=file.filter(a=>!a.own&&a.t>=lo&&a.t<hi);
 if(marks.some(a=>!a.valid||a.t<lo+50000||a.t>hi-100000))return null;
 return +!!marks.length
}
function prepInter(d){
 let raw=[],funnel={triples:0,repeated:0,paused:0,ambiguous:0};
 for(let v of d.runs){
  for(let i=2;i<v.length;i++){
   let a=v[i-2],b=v[i-1],c=v[i],gap=c.t-b.end;
   funnel.triples++;
   if(compare(a,b,d.strict)!==3)continue;
   funnel.repeated++;
   if(gap<300000||gap>1e7)continue;
   funnel.paused++;
   let file=d.files.get(b.file),A=event(file,b,c);
   if(A===null){funnel.ambiguous++;continue}
   raw.push({A,gap,a,b,c,day:b.day,id:raw.length,three:[a,b,c],past:event(file,a,b),
    change:+(compare(b,c,d.strict)!==3)})
  }
 }
 return {raw,funnel}
}
function sign(dayRows,key){
 if(!dayRows.length)return {};
 let g=[...indexBy(dayRows,r=>group(r.day)).values()];
 let sums=g.map(v=>v.reduce((s,r)=>s+r[key],0)),vals=[0];
 for(let x of sums)vals=vals.flatMap(y=>[y+x,y-x]);
 let est=mean(dayRows.map(x=>x[key]));
 let del=g.map((v,j)=>g.length>1?(est*dayRows.length-sums[j])/(dayRows.length-v.length):null);
 return {groups:g.length,est,p:vals.filter(x=>x>=est*dayRows.length-1e-9).length/vals.length,
   range:g.length>1?[Math.min(...del),Math.max(...del)]:null}
}
function matchInterrupt(raw,within=false){
 const E=raw.filter(x=>x.A),C=raw.filter(x=>!x.A);
 let edges=[];
 for(let x of E)for(let y of C){
  if(x.day!==y.day||x.b.n!==y.b.n||(within&&x.b.file!==y.b.file))continue;
  if(ratio(x.gap,y.gap)>1.25||ratio(x.b.d,y.b.d)>1.25)continue;
  if(x.three.some(t=>y.three.includes(t)))continue;
  let cost=Math.abs(Math.log(x.gap/y.gap))+Math.abs(Math.log(x.b.d/y.b.d))+form(x.b,y.b);
  edges.push({x,y,cost})
 }
 edges.sort((p,q)=>p.cost-q.cost||p.x.id-q.x.id||p.y.id-q.y.id);
 let pairs=[],used=new Set();
 for(let e of edges){
  let rows=e.x.three.concat(e.y.three);
  if(rows.some(z=>used.has(z)))continue;
  for(let z of rows)used.add(z);
  pairs.push(e)
 }
 return {pairs,edges}
}
function reportInterrupt(data){
 let {raw,funnel}=prepInter(data);
 const describe=rows=>({n:rows.length,changes:rows.filter(r=>r.change).length,
  pause:rows.length?med(rows.map(r=>r.gap/1e6)):null,days:unique(rows.map(r=>r.day)).length});
 function packed(v){
  let used=new Set(),n=0;
  for(let r of v)if(!r.three.some(t=>used.has(t))){n++;r.three.forEach(t=>used.add(t))}
  return n
 }
 function describePairs(within){
  let {pairs,edges}=matchInterrupt(raw,within);
  let by=[...indexBy(pairs,p=>p.x.day)].map(([day,v])=>{
    let x=v.reduce((s,z)=>s+z.x.change,0),y=v.reduce((s,z)=>s+z.y.change,0);
    return {day,n:v.length,x,y,diff:(x-y)/v.length}
  });
  let groups=[...indexBy(edges,p=>p.x.day).values()];
  let bound=groups.reduce((s,k)=>{
   let x=unique(k.map(z=>z.x)).sort((a,b)=>a.id-b.id);
   let y=unique(k.map(z=>z.y)).sort((a,b)=>a.id-b.id);
   return s+Math.min(packed(x),packed(y),Math.floor(packed(unique(x.concat(y)).sort((a,b)=>a.id-b.id))/2))
  },0);
  let prior=pairs.filter(q=>q.x.past!==null&&q.y.past!==null);
  return {edges:edges.length,maxPairs:bound,n:pairs.length,maxGroups:unique(edges.map(p=>group(p.x.day))).length,
   exposed:describe(pairs.map(p=>p.x)),control:describe(pairs.map(p=>p.y)),daily:by,
   prev:[prior.length,prior.filter(z=>z.x.past).length,prior.filter(z=>z.y.past).length],
   signs:sign(by,'diff')}
 }
 return {funnel,exposed:describe(raw.filter(x=>x.A)),control:describe(raw.filter(x=>!x.A)),
  match:describePairs(false),local:describePairs(true)}
}

// Independent enumeration conditional on the observed block and the positions.
function exact(data,common=false){
 let log=range(11).map(()=>[]);
 for(let rows of data.runs){
  if(rows.length<2)continue;
  let nx=rows.length;
  let byCount=rows.map(r=>r.c.length);
  const keys=unique(byCount);
  function gap(c){
   let first=c[0],dur=c[c.length-1]-first;
   let pt=[1,2,3].map(k=>{
    let m=k*(c.length-1),t=m%4,i=(m-t)/4;
    return ((4-t)*(c[i]-first)+t*(c[i+1]-first))/(4*dur)
   });
   return {pt,dur}
  }
  let f=rows.map(v=>gap(v.c));
  let M=f.map(a=>f.map(b=>{
   let same=Math.abs(a.dur-b.dur)<=Math.min(a.dur,b.dur)/5+1e-7;
   let shape=a.pt.reduce((t,x,j)=>t+Math.abs(x-b.pt[j]),0)<=.15+1e-12;
   return [+(same&&shape),+same,+shape]
  }));
  let counts=keys.map(k=>byCount.filter(n=>n===k).length);
  let matches=M.map((v,i)=>keys.map(k=>[0,1,2].map(j=>
    v.reduce((s,w,h)=>s+((i!==h&&byCount[h]===k)?w[j]:0),0))));
  let cats=byCount.map(n=>keys.indexOf(n));
  // Falling-factorial ratios, including different anchor choices.
  function prob(a,b,fixed){
   let samples=counts.map(()=>0),den=0,sums=[0,0,0];
   for(let j=a+1;j<=b;j++)samples[cats[j]]++;
   for(let i=0;i<nx;i++){
    if(fixed&&cats[i]!==cats[a])continue;
    den++;
    for(let j=0;j<3;j++){
     let p=1;
     if(!fixed){
      let ok=matches[i].reduce((s,v)=>s+v[j],0);
      for(let z=0;z<b-a;z++)p*=Math.max(0,ok-z)/(nx-1-z)
     }else{
      for(let q=0;q<keys.length;q++){
       let divisor=counts[q]-(cats[i]===q?1:0);
       for(let z=0;z<samples[q];z++)p*=Math.max(0,matches[i][q][j]-z)/(divisor-z)
      }
     }
     sums[j]+=p
    }
   }
   return sums.map(x=>x/den)
  }
  for(let a=nx-2;a>=0;a--){
   if(common&&nx-a<=6)continue;
   let choices=range(6).map(j=>a+j+1<nx?a+j+1:-1);
   for(let lo of [0,3,6,12,24]){
    let hi=lo===0?3:2*lo;
    choices.push(rows.findIndex((r,j)=>j>a&&r.t-rows[a].t>=lo*1e6&&r.t-rows[a].t<hi*1e6))
   }
   choices.forEach((b,k)=>{
    if(b<0)return;
    let scored=[0,1,2].map(h=>+M[a].slice(a+1,b+1).every(x=>x[h]));
    log[k].push({day:rows[a].day,scored,end:M[a][b][0],dt:(rows[b].t-rows[a].t)/1e6,
     free:prob(a,b,false),fixed:prob(a,b,true)})
   })
  }
 }
 return log.map(v=>{
  if(!v.length)return null;
  let daily=[...indexBy(v,x=>x.day).values()];
  let by=f=>mean(daily.map(q=>mean(q.map(f))));
  let result={n:v.length,hits:v.reduce((a,x)=>a+x.scored[0],0),
   days:daily.length,seconds:med(v.map(x=>x.dt)),end:by(x=>x.end),pool:mean(v.map(x=>x.scored[0]))};
  for(let key of ["scored","free","fixed"])result[key]=[0,1,2].map(j=>by(x=>x[key][j]));
  return result
 })
}
function extraInter(data,history,complete){
 let {raw}=prepInter(data);
 if(complete)raw=raw.filter(x=>!x.A||data.files.get(x.b.file).every(r=>r.own||
  r.t<x.b.end||r.t>=x.c.t||r.c.at(-1)<=x.c.t-1e5));
 if(history)raw=raw.filter(x=>x.past!==null).map(x=>({...x,day:x.day+"_"+x.past}));
 let {pairs}=matchInterrupt(raw);
 let by=[...indexBy(pairs,p=>p.x.b.day)].map(([day,v])=>{
  let x=v.reduce((s,z)=>s+z.x.change,0),y=v.reduce((s,z)=>s+z.y.change,0);
  return {day,n:v.length,x,y,diff:(x-y)/v.length}
 });
 let contrasts=[...indexBy(by,r=>group(r.day)).values()].map(z=>mean(z.map(y=>y.diff)));
 let m=contrasts.filter(y=>Math.abs(y)>1e-10).length;
 return {pairs:pairs.length,entry:pairs.filter(q=>q.x.change).length,
  control:pairs.filter(q=>q.y.change).length,informative:m,minTail:2**(-m),signs:sign(by,"diff")}
}
function post(data){
 let F=exact(data),G=exact(data,true);
 return {full:F,six:G,inter:[[false,false],[true,false],[false,true],[true,true]].map(
  ([a,b])=>extraInter(data,a,b))}
}

function localChecks(data){
 let out=[];
 for(let mode of ["free","fixed","six","both"]){
  let trials=[];
  for(let v of data.runs){
   let n=v.length;if(n<3)continue;
   let groups=range(n).map(i=>range(n).filter(j=>
    ((mode!=="fixed"&&mode!=="both")||v[i].n===v[j].n)&&
    ((mode!=="six"&&mode!=="both")||Math.floor(i/6)===Math.floor(j/6))));
   let same=v.map(x=>v.map(y=>compare(x,y)===3));
   for(let t=0;t<n-2;t++){
    let pos=0,total=0;
    for(let i of groups[t])for(let j of groups[t+1])if(j!==i){
     for(let k of groups[t+2])if(k!==i&&k!==j){
      total++;if(same[i][j]&&same[i][k])pos++
     }
    }
    trials.push({day:v[t].day,y:+(same[t][t+1]&&same[t][t+2]),
     ref:pos/total,variable:pos>0&&pos<total})
   }
  }
  let days=[...indexBy(trials,x=>x.day)].map(([day,q])=>({day,n:q.length,
   obs:mean(q.map(x=>x.y)),ref:mean(q.map(x=>x.ref)),
   variable:q.filter(x=>x.variable).length}));
  out.push({mode,n:trials.length,variable:trials.filter(x=>x.variable).length,
   obs:mean(days.map(d=>d.obs)),ref:mean(days.map(d=>d.ref)),
   byDay:days})
 }
 return out
}

// A second reconstruction from the files. May uses the same BIFF reader.
function verify(source,data,base,interrupt,detail){
 const records=[];
 if(source==="S04"){
  for(let [key,b] of Object.entries(input.S04)){
   xls(b).slice(1).forEach((a,i)=>{
    if(a[1]===1||a[1]===0)records.push({id:i+2,key,b:a[1]===1,day:key.slice(2,5),
     z:a.slice(4,4+a[0]).map(t=>Math.round(t*1000000))})
   })
  }
 }else{
  let lines=input[source].trimEnd().split(/\r?\n/),names=lines[0].split(",");
  for(let i=1;i<lines.length;i++){
   let fields=lines[i].replace(/"(?:[^"]|"")*"/g,"_").split(",");
   const get=k=>fields[names.indexOf(k)];
   let day=get("REC").slice(2,6);
   if(!tags.includes(day)||!(+get("Whale")>0))continue;
   let t=parseFloat(get("TsTo")),z=[Math.round(1e6*t)];
   for(let j=1;j<+get("nClicks");j++){t+=parseFloat(get("ICI"+j));z.push(Math.round(1e6*t))}
   let key=[get("REC"),get("Bout")||"",day==="091a"&&z[0]>=6432e6].join("/");
   records.push({id:i+1,key,b:+get("Whale")===1,z,day})
  }
 }
 records.sort((u,v)=>u.z[0]-v.z[0]||u.id-v.id);
 let ord=0,usable=[],events=[],slots=range(11).map(()=>[0,0]);
 function coords(r){
  let u=r.z,den=u.at(-1)-u[0],g=[0];
  for(let i=1;i<u.length;i++)g.push(g.at(-1)+(u[i]-u[i-1])/den);
  return [0.25,0.5,0.75].map(x=>{
   let f=(g.length-1)*x,l=Math.floor(f),h=Math.ceil(f);
   return g[l]+(g[h]-g[l])*(f-l)
  })
 }
 function shape(x,y){return x.points.reduce((s,a,j)=>s+Math.abs(a-y.points[j]),0)/3}
 function close(x,y){
  let u=x.d,v=y.d;
  return Math.max(u,v)*5<=Math.min(u,v)*6&&shape(x,y)<=.050000000001
 }
 for(let rows of indexBy(records,x=>x.key).values()){
  // Chronological click sweep to mark rows with shared arrivals.
  let ticks=[];
  for(let r of rows){
   r.order=ord++;
   r.ok=r.z.length>=3&&r.z.slice(1).every((t,i)=>t-r.z[i]>=15000&&t-r.z[i]<=600000);
   r.d=r.z.at(-1)-r.z[0];r.points=coords(r);
   for(let t of r.z)ticks.push([t,r])
  }
  ticks.sort((x,y)=>x[0]-y[0]);
  for(let i=0;i<ticks.length;i++){
   for(let j=i-1;j>=0&&ticks[i][0]-ticks[j][0]<=2000;j--){
    if(ticks[i][1]!==ticks[j][1])ticks[i][1].ok=ticks[j][1].ok=false
   }
  }
  let B=rows.filter(x=>x.b),A=rows.filter(x=>!x.b);
  for(let l=0;l<B.length;l++){
   let r=B[l];if(!r.ok)continue;
   usable.push(r.key+":"+r.id);
   let ok=1,seen=new Set();
   for(let j=l+1;j<B.length;j++){
    let next=B[j],prior=B[j-1],elapsed=next.z[0]-r.z[0];
    if(!next.ok||next.z[0]<prior.z.at(-1)||next.z[0]-prior.z[0]>12000000)break;
    if(!close(r,next))ok=0;
    if(j-l<=6){slots[j-l-1][0]++;slots[j-l-1][1]+=ok}
    let h=[3,6,12,24,48].findIndex(hi=>elapsed<hi*1e6);
    if(h!==-1&&!seen.has(h)){slots[h+6][0]++;slots[h+6][1]+=ok;seen.add(h)}
    if(j!==l+2||!close(r,prior))continue;
    let start=prior.z.at(-1),end=next.z[0],gap=end-start;
    if(gap<300000||gap>10000000)continue;
    let v=A.filter(x=>x.z[0]<end&&x.z[0]>=start);
    if(!v.every(x=>x.ok&&x.z[0]-start>=50000&&end-x.z[0]>=100000))continue;
    events.push({tag:r.day,first:r,ref:prior,edge:j,id:events.length,pause:gap,
     a:v.length>0,changed:!close(prior,next)})
   }
  }
 }
 let seen=data.runs.flat().map(x=>x.file+":"+x.id);
 if(seen.join(",")!==usable.join(","))throw Error("different eligible calls "+source);
 if(slots.some(([n,h],j)=>n!==base[j].n||h!==base[j].hits))throw Error("retention");
 let taken=[],tot=0,ea=0,cb=0;
 for(let [tag,es] of indexBy(events,x=>x.tag)){
  let options=es.filter(x=>x.a).flatMap(x=>es.filter(y=>!y.a).map(y=>[x,y]))
   .filter(([x,y])=>x.ref.z.length===y.ref.z.length&&
    Math.abs(x.pause-y.pause)<=Math.min(x.pause,y.pause)/4&&
    Math.abs(x.ref.d-y.ref.d)<=Math.min(x.ref.d,y.ref.d)/4)
   .map(([x,y])=>[x,y,Math.abs(Math.log(x.pause/y.pause))+
     Math.abs(Math.log(x.ref.d/y.ref.d))+shape(x.ref,y.ref)]);
  function conflict(x,y){return x.ref.key===y.ref.key&&Math.abs(x.edge-y.edge)<3}
  let n=0,a=0,b=0;
  for(;;){
   let best=null;
   for(let p of options){
    let [x,y,c]=p;
    if(best&&c>=best[2])continue;
    if(conflict(x,y)||taken.some(z=>conflict(z,x)||conflict(z,y)))continue;
    best=p
   }
   if(!best)break;
   taken.push(best[0],best[1]);n++;a+=+best[0].changed;b+=+best[1].changed
  }
  if(n&&!interrupt.match.daily.some(x=>x.day===tag&&x.n===n&&x.x===a&&x.y===b))throw Error("pairs "+tag);
  tot+=n;ea+=a;cb+=b
 }
 if(tot!==interrupt.match.n||ea!==interrupt.match.exposed.changes||cb!==interrupt.match.control.changes)
  throw Error("different interruption table");
 if(detail.full.some((v,j)=>Math.abs(v.scored[0]-base[j].rate)>1e-9))throw Error("date weighting");
 return {roles:seen.length,targets:slots,eligibleEvents:events.length,pairs:tot,changed:[ea,cb]}
}


const results={};
for(let key of ["S19A","S01","S04"]){
 const data=build(key),H=horizons(data);
 const base=evaluate(H),fixed=evaluate(H,"fixed");
 const changes=reportInterrupt(data),extra=post(data);
 const local=localChecks(data);
 for(let j=0;j<2;j++){
  if(Math.abs(local[j].ref-extra.full[1][j?"fixed":"free"][0])>1e-10)throw Error("enumeration")
 }
 const variants=[[10000],[2000,true],[2000,false,true]].map(settings=>{
  let d=build(key,...settings);
  return {settings,stats:d.stats,base:evaluate(horizons(d),"free",0),changes:reportInterrupt(d)}
 });
 results[key]={stats:data.stats,base,fixed,changes,extra,local,variants,
   verified:verify(key,data,base,changes,extra)}
}
console.log(JSON.stringify(results,null,2));
