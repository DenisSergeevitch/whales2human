// whales2human, 2026-12-27. Does a second role take the floor after a repeat? No raw records in this file.
// Save the plain text as repeat-turn.mjs (UTF-8). Run: node repeat-turn.mjs DATA > scores.json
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
const unique=a=>[...new Set(a)];
const us=t=>Math.round(t*1e6);
function catalogue(data,source,all=false){
 let out=[], total=0, blank=0;
 if(source==="S04"){
  for(let [filename,bytes] of Object.entries(data)){
   let day=filename.slice(2,5);
   xls(bytes).forEach((r,i)=>{
    if(!i)return;
    total++;
    if(![0,1].includes(r[1]))blank++;
    if(!Number.isInteger(r[0])||r[0]<1)throw Error(filename);
    let c=Array.from({length:r[0]},(_,j)=>us(r[4+j]));
    out.push({day,file:filename,id:i+1,own:[0,1].includes(r[1])?r[1]:-1,c,t:c[0]})
   })
  }
 }else{
  for(let r of csv(data)){
   total++;
   let day=r.REC.slice(2,6);
   if((!all&&!tags.includes(day))||!(+r.Whale>0))continue;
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

// A and B are local catalogue roles. All times below are integer microseconds.
const S=1000000, start=1500000, edge=50000;
const count=(v,f)=>v.filter(f).length;
const between=(t,lo,hi)=>lo<=t&&t<hi;
const addr=r=>r.file+"#"+r.id;
function history(rows,p,b,guard){
 const end=b.c.at(-1),cut=end+start;
 if([p,b].some(r=>r.c.length<3||r.c.some((v,i)=>!Number.isFinite(v)||
  (i>0&&(v-r.c[i-1]<15000||v-r.c[i-1]>600000)))))return "bad";
 if(p.c.at(-1)>=b.t||b.t-p.t>12*S)return "gap";
 for(let r of [p,b]){
  if(rows.some(s=>s!==r&&s.t<cut&&s.c.some(v=>v<cut&&
   r.c.some(t=>Math.abs(t-v)<=guard))))return "shared"
 }
 let u=descriptor(p),v=descriptor(b);
 if(compare(u,v)!==3)return "different";
 if(rows.some(r=>r!==b&&r.own===1&&between(r.t,b.t,cut)))return "earlyB";
 let inA=(lo,hi)=>rows.some(r=>r.own===0&&between(r.t,lo,hi));
 if(inA(end,end+edge))return "near";
 if(rows.some(r=>r.own<0&&between(r.t,Math.min(p.t,end-6*S),cut)))return "unknown";
 return {cue:inA(end+edge,cut),past:inA(end-6*S,end),
  before:+inA(u.end+edge,Math.min(u.end+start,end)),gap:b.t-p.t}
}
function later(rows,b,h){
 const end=b.c.at(-1),stop=end+h*S;
 const v=rows.filter(r=>between(r.t,end+start,stop));
 const a=v.find(r=>r.own===0),w=v.find(r=>r.own===1);
 return {B:+!!w,A:+!!a,Bonly:+(!!w&&!a),Aonly:+(!!a&&!w),both:+(!!a&&!!w),
  neither:+(!a&&!w),unknown:+v.some(r=>r.own<0),
  firstA:+(!!a&&(!w||w.t-a.t>edge)),firstB:+(!!w&&(!a||a.t-w.t>edge)),
  tie:+(!!a&&!!w&&Math.abs(w.t-a.t)<=edge),bracket:+rows.some(r=>r.t>=stop),
  next:w?addr(w):null}
}
function issue(key,guard=2000){
 const cat=catalogue(input[key],key);
 let log={rows:cat.total,blank:cat.blank,selected:cat.out.length,
  files:0,anchors:0,first:0,issued:0,mutationChecks:0},cases=[];
 for(let [file,rows] of indexBy(cat.out,r=>r.file)){
  log.files++;
  let own=rows.filter(r=>r.own===1);
  log.anchors+=own.length;
  if(own.length)log.first++;
  for(let i=1;i<own.length;i++){
   let b=own[i],p=own[i-1],h=history(rows,p,b,guard);
   if(typeof h==="string"){log[h]=(log[h]||0)+1;continue}
   let cut=b.c.at(-1)+start;
   const past=rows.filter(r=>r.t<cut).map(r=>r===b||r===p?r:{...r,c:r.c.filter(x=>x<cut)});
   for(let j=0;j<3;j++){
    let v=j===0?past:past.concat([{t:cut,c:[cut],own:j-1}]);
    if(JSON.stringify(h)!==JSON.stringify(history(v,p,b,guard)))throw Error("future");
    log.mutationChecks++
   }
   cases.push({...h,p,b,x:descriptor(b),day:b.day,file,
    six:later(rows,b,6),twelve:later(rows,b,12)});
   log.issued++
  }
 }
 log.days=unique(cases.map(r=>r.day)).length;
 log.activeFiles=unique(cases.map(r=>r.file)).length;
 return {log,cases}
}
const cmp=(u,v)=>u.file<v.file?-1:u.file>v.file?1:u.b.id-v.b.id;
function pair(cases,local=false,historyMatch=false){
 let edges=[];
 for(let u of cases.filter(t=>t.cue))for(let v of cases.filter(t=>!t.cue)){
  if(historyMatch&&u.before!==v.before)continue;
  if(u.day!==v.day||u.past!==v.past||u.x.n!==v.x.n||local&&u.file!==v.file)continue;
  if(u.p===v.b||u.b===v.p||ratio(u.x.d,v.x.d)>1.25||ratio(u.gap,v.gap)>1.25)continue;
  let cost=Math.abs(Math.log(u.x.d/v.x.d))+Math.abs(Math.log(u.gap/v.gap))+form(u.x,v.x);
  edges.push({u,v,cost})
 }
 edges.sort((a,b)=>a.cost-b.cost||cmp(a.u,b.u)||cmp(a.v,b.v));
 let used=new Set(),pairs=[];
 for(let {u,v} of edges){
  let ids=[u.p,u.b,v.p,v.b];
  if(ids.some(x=>used.has(x)))continue;
  ids.forEach(x=>used.add(x));pairs.push([u,v])
 }
 return {edges:edges.length,pairs}
}
const metrics=["B","A","Bonly","Aonly","both","neither","firstA","firstB","tie","unknown","bracket"];
function stats(arm,h){
 const totals=Object.fromEntries(metrics.map(k=>[k,count(arm,r=>r[h][k])]));
 const next=arm.map(r=>r[h].next).filter(Boolean),links=[...indexBy(next,x=>x).values()];
 return {n:arm.length,...totals,prior:count(arm,r=>r.before),
  Btargets:links.length,reused:count(links,v=>v.length>1),
  Bunknown:count(arm,r=>!r[h].bracket&&!r[h].B)}
}
const daySet=v=>[...indexBy(v,r=>r[0].day)].sort((a,b)=>a[0].localeCompare(b[0]));
function signTest(d,k){
 const dif=d.map(r=>r[k]),obs=avg(dif);
 if(!d.length)return null;
 const by=[...indexBy(d,r=>group(r.day)).values()].map(v=>v.reduce((a,t)=>a+t[k],0));
 const omit=by.length>1?unique(d.map(t=>group(t.day))).map(g=>mean(d.filter(t=>group(t.day)!==g).map(t=>t[k]))):[];
 let sums=[0];
 for(let v of by)sums=sums.flatMap(x=>[x+v,x-v]);
 return {delta:obs,p:count(sums,s=>s>=obs*d.length-1e-10)/sums.length,
  informative:count(by,v=>Math.abs(v)>1e-12),
  leave:omit.length?[Math.min(...omit),Math.max(...omit)]:null}
}
function score(pairs,h){
 const d=daySet(pairs).map(([day,v])=>{
  let a=stats(v.map(z=>z[0]),h),b=stats(v.map(z=>z[1]),h),n=v.length;
  return {day,n,cue:a,control:b,lossB:(b.B-a.B)/n,gainAonly:(a.Aonly-b.Aonly)/n,
   gainA:(a.A-b.A)/n,firstA:(a.firstA-b.firstA)/n,prior:(a.prior-b.prior)/n,
   low:(b.B-a.B-a.Bunknown)/n,high:(b.B+b.Bunknown-a.B)/n}
 });
 const tests=Object.fromEntries(["lossB","gainAonly","gainA","firstA","prior"].map(k=>[k,signTest(d,k)]));
 return {n:pairs.length,groups:unique(d.map(r=>group(r.day))).length,
  cue:stats(pairs.map(z=>z[0]),h),control:stats(pairs.map(z=>z[1]),h),
  tests,limits:[avg(d.map(r=>r.low)),avg(d.map(r=>r.high))],daily:d}
}
function twoTags(cases){
 let all=catalogue(input.S19A,"S19A",true).out;
 let lines=new Map(all.map(r=>[r.id,r])),links=new Map(),out=[];
 for(let e of csv(pairtext)){
  if(e.table!=="S19A")continue;
  for(let [i,j] of [[+e.line,+e.other_line],[+e.other_line,+e.line]]){
   if(!links.has(i))links.set(i,j)
  }
 }
 const has=b=>all.some(r=>r.file===b.file&&between(r.t-b.c.at(-1),start,6*S));
 for(let v of cases){
  if(!links.has(v.b.id))continue;
  let w=lines.get(links.get(v.b.id));
  if(!w||!Number.isFinite(w.c.at(-1)))throw Error("other view");
  let a=has(v.b),b=has(w);
  out.push({day:v.day,pair:[v.b.id,w.id],view:+a+""+(+b),cue:v.cue})
 }
 return {n:out.length,cells:Object.fromEntries(["00","01","10","11"].map(k=>[k,count(out,r=>r.view===k)])),
  daily:[...indexBy(out,r=>r.day)].map(([day,v])=>[day,v.length,count(v,r=>r.view==="01"),count(v,r=>r.view==="10")]),
  disagree:out.filter(r=>r.view==="01"||r.view==="10")}
}

function pairedViews(cases){
 const cat=catalogue(input.S19A,"S19A",true).out;
 const lines=new Map(cat.map(r=>[r.id,r])),links=new Map(),all=new Set();
 const codes=csv(input.S19A).map(r=>+r.Whale);
 for(let u of csv(pairtext).filter(r=>r.table==="S19A")){
  for(let [a,b] of [[+u.line,+u.other_line],[+u.other_line,+u.line]]){
   if(!links.has(a))links.set(a,b);
   all.add(a+"/"+b)
  }
 }
 function classify(b){
  let r=cat.find(s=>s.file===b.file&&between(s.t-b.c.at(-1),start,6*S));
  return [r?(codes[r.id-2]===codes[b.id-2]?"same":"change"):"none",r?.id]
 }
 const cell={},byDay={},conflicts=[];
 let linked=0,both=0,agree=0;
 for(let t of cases){
  let i=t.b.id,j=links.get(i);if(!j)continue;
  let [a,p]=classify(lines.get(i)),[b,q]=classify(lines.get(j));
  let k=a+"/"+b;cell[k]=(cell[k]||0)+1;
  let row=byDay[t.day]??={n:0,both:0,agree:0,linked:0};row.n++;
  if(p&&q){
   both++;row.both++;
   if(a===b){agree++;row.agree++}
   if(all.has(p+"/"+q)){linked++;row.linked++}
   if(a!==b)conflicts.push([i,j,p,q])
  }
 }
 return {both,agree,linked,cell,byDay,conflicts}
}
function timing(key,cases,pairs){
 const files=indexBy(catalogue(input[key],key).out,r=>r.file);
 function delay(t){
  let rows=files.get(t.file),end=t.x.end;
  function first(role){
   let w=rows.find(r=>r.own===role&&between(r.t-end,start,6*S));
   return w?w.t-end:Infinity
  }
  let forecast=t.gap-t.x.d;
  return [first(0),first(1),between(forecast,start,6*S)?forecast:Infinity]
 }
 const F=(a,b)=>+(a+edge<b);
 let detail=pairs.map(([u,v])=>{
  let [a,b,m]=delay(u),[c,d,n]=delay(v);
  let x=F(a,b),y=F(c,d),w=F(a,d),z=F(c,b);
  if(x!==u.six.firstA||y!==v.six.firstA)throw Error("first place");
  const component=(x+w-z-y)/2;
  return {day:u.day,x,y,w,z,A:component,B:x-y-component,
   projCue:F(a,m),projControl:F(c,n),hitsCue:+isFinite(m),hitsControl:+isFinite(n),
   BafterA:x*+isFinite(b),controlBafterA:y*+isFinite(d),
   AafterB:F(b,a)*+isFinite(a),controlAafterB:F(d,c)*+isFinite(c)}
 });
 function effects(v){
  let days=[...indexBy(v,x=>x.day).values()];
  const fields=Object.keys(v[0]||{}).slice(1);
  let total={},balanced={};
  for(let k of fields){
   total[k]=v.reduce((a,b)=>a+b[k],0);
   balanced[k]=avg(days.map(q=>mean(q.map(x=>x[k]))))
  }
  return {n:v.length,days:days.length,total,balanced}
 }
 let extra=pair(cases,false,true);
 return {all:effects(detail),without061b:effects(detail.filter(x=>x.day!=="061b")),
  pastMatched:score(extra.pairs,"six"),view:key==="S19A"?pairedViews(cases):null}
}
function trace(key,cases,pairs){
 function follow(v){
  let a=v.filter(t=>t.six.Aonly),f=v.filter(t=>t.six.firstA);
  return {alone:a.length,back:count(a,t=>t.twelve.B),
   stillListedLater:count(a,t=>!t.twelve.B&&t.twelve.bracket),
   noLaterMarker:count(a,t=>!t.twelve.B&&!t.twelve.bracket),
   first:f.length,backBy12:count(f,t=>t.twelve.B)}
 }
 const selected=new Set(pairs.flat());
 let out={cue:follow(pairs.map(q=>q[0])),control:follow(pairs.map(q=>q[1])),
  beforeMatchingCue:follow(cases.filter(x=>x.cue)),beforeMatchingControl:follow(cases.filter(x=>!x.cue)),
  excludedCue:stats(cases.filter(x=>x.cue&&!selected.has(x)),"six"),
  disagreements:["10","01","11","00"].map(k=>[k,count(pairs,([x,y])=>x.six.B+""+y.six.B===k)])};
 if(key==="S04")return out;
 const codes=csv(input[key]).map(r=>+r.Whale);
 let files=indexBy(catalogue(input[key],key).out,t=>t.file);
 function restrict(r){
  let a=files.get(r.file),end=r.x.end;
  let nums=unique(a.filter(t=>!t.own&&between(t.t-end,-6*S,start)).map(t=>codes[t.id-2]));
  if(nums.length!==1)return null;
  const keep=a.filter(t=>t.own||codes[t.id-2]===nums[0]);
  return {...r,six:later(keep,r.b,6)}
 }
 let narrow=pairs.map(p=>p.map(restrict)).filter(p=>p.every(Boolean));
 return {...out,single:score(narrow,"six")}
}

// Independent reconstruction from the original text or worksheet cells.
// The numeric BIFF reader, tag list and microsecond unit are shared.
function recount(key,expected){
 const files={};
 function put(f,day,i,role,arr){
  let c=arr.map(t=>Math.round(t*1000000));
  (files[f]??=[]).push({f,day,i,role,c,t:c[0],e:c.at(-1),D:c.at(-1)-c[0]})
 }
 if(key==="S04"){
  for(let [f,bytes] of Object.entries(input.S04)){
   let rows=xls(bytes);
   for(let i=1;i<rows.length;i++){
    let v=rows[i];put(f,f.substring(2,5),i+1,[0,1].includes(v[1])?v[1]:-1,v.slice(4,4+v[0]))
   }
  }
 }else{
  let lines=input[key].trimEnd().split(/\r?\n/),cols=lines[0].split(",");
  for(let i=1;i<lines.length;i++){
   let cells=lines[i].replace(/"(?:[^"]|"")*"/g,v=>v.replaceAll(",",";").slice(1,-1)).split(",");
   if(cells.length!==cols.length)throw Error("independent CSV");
   let field=k=>cells[cols.indexOf(k)]||"";
   let rec=field("REC"),d=rec.substring(2,6),z=Number(field("Whale"));
   if(!tags.includes(d)||!(z>0))continue;
   let clicks=[Number(field("TsTo"))];
   for(let j=1;j<Number(field("nClicks"));j++)clicks.push(clicks.at(-1)+Number(field("ICI"+j)||NaN));
   let side=d==="091a"&&Math.round(clicks[0]*1e6)>=6432000000;
   put([rec,field("Bout"),side].join("/"),d,i+1,Number(z===1),clicks)
  }
 }
 function shape(x){
  let n=x.c.length-1;
  return [1,2,3].map(q=>{
   let r=n*q,l=r>>2,f=r%4;
   return ((4-f)*(x.c[l]-x.t)+f*(x.c[l+1]-x.t))/(4*x.D)
  })
 }
 function distance(x,y){
  let a=shape(x),b=shape(y);
  return a.reduce((s,t,i)=>s+Math.abs(t-b[i]),0)/3
 }
 function close(a,b){return a*4<=5*b&&b*4<=5*a}
 let all=[];
 for(let rows of Object.values(files)){
  rows.sort((a,b)=>a.t===b.t?a.i-b.i:a.t-b.t);
  let prev;
  for(let x of rows){
   if(x.role!==1)continue;
   let p=prev;prev=x;
   if(!p||p.e>=x.t||p.t+12000000<x.t)continue;
   if([p,x].some(r=>r.c.length<3||r.c.slice(1).some((v,i)=>
    !(v>=r.c[i]+15000&&v<=r.c[i]+600000))))continue;
   if(x.D*5>6*p.D||p.D*5>6*x.D||distance(x,p)>.05+1e-12)continue;
   let cue=false,past=false,bad=false;
   let next=[Infinity,Infinity];
   for(let r of rows){
    let dt=r.t-x.e;
    if(dt>=1500000){
     if(r.role>=0)next[r.role]=Math.min(next[r.role],dt);
     continue
    }
    if(r.role===1&&r!==x&&r.t>=x.t)bad=true;
    if(r.role<0&&(dt>=-6000000||r.t>=p.t))bad=true;
    if(r.role===0){
     if(dt>=0&&dt<50000)bad=true;
     if(dt>=50000)cue=true;
     if(dt<0&&dt>=-6000000)past=true
    }
    if(r.t>x.e+2000||r.e<p.t-2000)continue;
    for(let b of [p,x])if(b!==r){
     for(let t of b.c)for(let u of r.c)if(t>=u-2000&&t<=u+2000)bad=true
    }
   }
   if(!bad)all.push({x,p,dt:x.t-p.t,past,cue,next})
  }
 }
 let follow=[0,0],wins=[0,0],seen=[],totals=[0,0,0,0,0,0],cross=[0,0];
 const loc=r=>r.x.f+"#"+r.x.i;
 all.sort((u,v)=>u.x.f===v.x.f?u.x.i-v.x.i:u.x.f<v.x.f?-1:1);
 let available=all.slice();
 for(;;){
  let min=Infinity,chosen=null;
  for(let u of available)if(u.cue)for(let v of available){
   if(v.cue||v.x.day!==u.x.day||v.past!==u.past||u.x.c.length!==v.x.c.length)continue;
   if(u.p===v.x||u.x===v.p||!close(u.dt,v.dt)||!close(u.x.D,v.x.D))continue;
   let cost=Math.abs(Math.log(u.x.D/v.x.D))+Math.abs(Math.log(u.dt/v.dt))+distance(u.x,v.x);
   if(cost<min){min=cost;chosen=[u,v]}
  }
  if(!chosen)break;
  let used=chosen.flatMap(z=>[z.x,z.p]);
  available=available.filter(z=>!used.includes(z.p)&&!used.includes(z.x));
  let cases=chosen.map((z,j)=>{
   let [a,b]=z.next;
   let a1=a<6000000,b1=b<6000000;
   if(a1&&!b1&&b<12000000)follow[j]++;
   if(a1&&(!b1||a+50000<b)&&b<12000000)wins[j]++;
   totals[j]+=+b1;totals[2+j]+=+(a1&&!b1);
   totals[4+j]+=+(a1&&(!b1||b-a>50000));
   let other=chosen[1-j].next[1];
   cross[j]+=+(a1&&(other>=6000000||other-a>50000));
   return [loc(z),+b1,+a1,+(b<12000000),+(a<12000000)]
  });
  seen.push(cases)
 }
 let {cue:a,control:b}=expected.six;
 let ref=[a.B,b.B,a.Aonly,b.Aonly,a.firstA,b.firstA];
 let t=expected.post.all.total;
 if(all.length!==expected.log.issued||JSON.stringify(seen)!==JSON.stringify(expected.pairs)||
   totals.some((n,i)=>n!==ref[i])||cross[0]!==t.w||cross[1]!==t.z)throw Error("recount "+key);
 for(let [i,r] of [expected.trace.cue,expected.trace.control].entries()){
  if(r.back!==follow[i]||r.backBy12!==wins[i])throw Error("trace mismatch")
 }
 return {issued:all.length,pairs:seen.length,totals,cross,follow,wins}
}
function panel(key){
 const {log,cases}=issue(key),p=pair(cases),arr=p.pairs;
 const strict=issue(key,10000),within=pair(cases,true);
 const raw=h=>({cue:stats(cases.filter(x=>x.cue),h),
   control:stats(cases.filter(x=>!x.cue),h),all:stats(cases,h)});
 return {trace:trace(key,cases,arr),post:timing(key,cases,arr),log,raw6:raw("six"),raw12:raw("twelve"),edges:p.edges,
  six:score(arr,"six"),twelve:score(arr,"twelve"),
  bracket:score(arr.filter(z=>z.every(t=>t.six.bracket)),"six"),
  same:score(within.pairs,"six"),wide:score(pair(strict.cases).pairs,"six"),
  wideLog:strict.log,other:key==="S19A"?twoTags(cases):null,
  pairs:arr.map(pair=>pair.map(x=>[addr(x.b),x.six.B,x.six.A,x.twelve.B,x.twelve.A]))}
}
const result=Object.fromEntries(["S19A","S01","S04"].map(key=>[key,panel(key)]));
for(let k of Object.keys(result))result[k].check=recount(k,result[k]);
console.log(JSON.stringify(result,null,2));
