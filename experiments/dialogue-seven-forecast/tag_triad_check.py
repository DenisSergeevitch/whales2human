"""Independent SQL interval/count check. No movement or cue scores."""
import csv, hashlib, json, math, re, sqlite3, sys
from pathlib import Path

def main(root,result):
    p=Path(root)
    expected={
      'deployments.csv':'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee',
      'next_click.py':'d2da983c70e441029dc44471fbaa7e294741679bddf6a72fcdc3ab345c698b42',
      'clocks.txt':'cc5e4129b3241ace7216d4f4ab629faf0b425696db3bd4a939c09f98550c0f02',
      's19a.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'}
    for n,h in expected.items():assert hashlib.sha256((p/n).read_bytes()).hexdigest()==h
    got=json.load(open(result));d=sqlite3.connect(':memory:')
    d.execute('create table wear(tag text, g text, lo real, hi real)')
    with (p/'deployments.csv').open() as f:
        for r in csv.DictReader(f):
            d.execute('insert into wear values(?,?,?,?)',(r['tag'],r['tag'][:-1],float(r['on_whale_s']),float(r['off_whale_s'])))
    groups=d.execute('select g,group_concat(tag) from wear group by g having count(*)>=3').fetchall()
    assert {g:ts.split(',') for g,ts in groups}==got['groups']
    offsets=[('sw15_078a','sw078a',0,1e9),('sw15_078b','sw078b',1224.22,1e9),('sw15_078c','sw078c',2466.84,16346.25)]
    d.execute('create table clock(tag text, short text, shift real, cutoff real)')
    d.executemany('insert into clock values(?,?,?,?)',offsets)
    windows=d.execute('select w.tag,lo+shift,min(hi,cutoff)+shift from wear w join clock c using(tag)').fetchall()
    assert {k:[a,b] for k,a,b in windows}==got['windows']
    a,b=d.execute('select max(lo+shift),min(min(hi,cutoff)+shift) from wear join clock using(tag)').fetchone()
    assert [a,b]==got['common']
    photos={m.group(1):int(m.group(2)) for m in re.finditer(r'^2015-03-19\s+(sw078[a-c])\s+(\d+)',(p/'clocks.txt').read_text(),re.M)}
    d.execute('create table photo(short text, id text)')
    d.executemany('insert into photo values(?,?)',[(k,str(v)) for k,v in photos.items()])
    assert {'sw15_'+k[2:]:v for k,v in photos.items()}==got['photo_ids']
    kinds=set('1+1+3 5R1 4R2 10i 5R2 6i 5R3 8R 3D 9i 7D2 7i 10R 2+3 6R 9R 4R1 7D1 8D 7C 1+31 3R 4D'.split())
    d.execute('create table cod(i int, tag text, rec text,bout text, person text,f int,valid int,s real,e real)')
    with (p/'s19a.csv').open() as f:
        for i,r in enumerate(csv.DictReader(f)):
            if r['Tag'] not in photos:continue
            f=int(r['Focal']=='1.0' and r['Whale']=='1')
            ok=False;s=e=None
            try:
                n=int(r['nClicks']); f2=int(float(r['Focal']));role=int(r['Whale'])
                if 2<=n<=41:
                    gaps=[float(r['ICI'+str(j)]) for j in range(1,n)]
                    s=float(r['TsTo']);duration=float(r['Duration']);total=sum(gaps);e=s+total
                    ok=(bool(r['REC']) and bool(r['Bout']) and f2 in (0,1) and (role==1)==(f2==1)
                        and all(math.isfinite(g) and g>0 for g in gaps) and math.isfinite(s)
                        and math.isfinite(duration) and duration>0 and abs(duration-total)<=.01
                        and r['guy_coda_type'] in kinds)
            except (ValueError,KeyError,OverflowError):pass
            d.execute('insert into cod values(?,?,?,?,?,?,?,?,?)',(i,r['Tag'],r['REC'],r['Bout'],r['IDN'],f,int(ok),s,e))
    d.execute('''create view clean as select x.* from cod x where x.valid=1 and not exists
      (select 1 from cod y where y.valid=1 and x.tag=y.tag and x.rec=y.rec and x.bout=y.bout and x.i<>y.i
       and y.s < x.e+.05 and x.s < y.e+.05)''')
    for full,short,shift,cut in offsets:
        ids=[r[0] for r in d.execute('select distinct person from cod where tag=? order by person',(short,))]
        assert ids==got['annotation_ids'][full]
        assert [r[0] for r in d.execute('select distinct person from cod where tag=? and f=1 order by person',(short,))]==got['focal_ids'][full]
        metrics=d.execute('select count(*),coalesce(sum(f),0),coalesce(sum(f*valid),0) from cod where tag=?',(short,)).fetchone()
        clean=d.execute('select count(*) from clean where tag=? and f=1',(short,)).fetchone()[0]
        assert dict(zip(('source_rows','raw_focal','valid_focal','clean_focal'),(*metrics,clean)))==got['counts'][full]
    for m in (0,60,120):
        query='''select c.tag,cast((x.e+c.shift)/300 as int) from clean x join clock c on x.tag=c.short join photo p on p.short=x.tag
          where f=1 and not exists(select 1 from cod y where y.tag=x.tag and y.person<>p.id) and x.s+c.shift>=? and x.e+c.shift<=?'''
        rows=d.execute(query,(a+m+60,b-m-60)).fetchall()
        assert {'anchors':{q[0]:sum(k==q[0] for k,_ in rows) for q in offsets},'total':len(rows),
                'bins':len(set(x[1] for x in rows)),'dates':int(bool(rows))}==got['eligible'][str(m)]
        rows=d.execute(query.replace('y.tag=x.tag and y.person<>p.id','y.tag=x.tag and y.f=1 and y.person<>p.id'),(a+m+60,b-m-60)).fetchall()
        assert {'anchors':{q[0]:sum(k==q[0] for k,_ in rows) for q in offsets},'total':len(rows),
                'bins':len(set(x[1] for x in rows)),'dates':int(bool(rows))}==got['post_count_focal_id_sensitivity'][str(m)]
    assert got['scores']==0
    print(json.dumps({'checked_groups':len(groups),'checked_identity_tags':len(photos),'checked_margins':3,'scores':0,'status':'agree'},sort_keys=True))
if __name__=='__main__':main(*sys.argv[1:])
