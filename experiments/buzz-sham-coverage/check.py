"""Independent SQL aggregation and Decimal arithmetic check of the case audit."""
from collections import Counter
import csv, json, hashlib, sqlite3, subprocess, sys
from decimal import Decimal as D
from pathlib import Path

def compare(expected, actual, label):
    if isinstance(expected, dict):
        assert set(expected)==set(actual),label
        for k,v in expected.items(): compare(v,actual[k],label+'.'+k)
    elif isinstance(expected,list):
        assert len(expected)==len(actual),label
        for i,v in enumerate(expected): compare(v,actual[i],f'{label}[{i}]')
    elif isinstance(expected,D):
        assert abs(expected-D(str(actual)))<D('0.000000002'),(label,expected,actual)
    else: assert expected==actual,(label,expected,actual)

def main(path):
    b=Path(path).read_bytes()
    assert hashlib.sha1(b'blob %d\x00'%len(b)+b).hexdigest()=='31cada600acc2dfb33a0ee170ddeb39fe3980ef8'
    db=sqlite3.connect(':memory:')
    db.execute('create table data(day,pair,tag,run,real,sham,base,cue,gain,sham_gain)')
    with open(path,newline='') as file:
        reader=csv.DictReader(file)
        db.executemany('insert into data values(?,?,?,?,?,?,?,?,?,?)',
          ((r['tag'][:-1],r['pair'],r['tag'],int(r['run']),r['real'],r['sham'],
            *(int(r[k]) if r[k] else None for k in ('base','cue','gain','sham_gain'))) for r in reader))
    assert db.execute('select count(*) from data').fetchone()[0]==3670
    assert not db.execute('select pair,tag,run from data group by pair,tag,run having count(*)>1').fetchall()
    assert not db.execute("""select * from data where
       (real='ok' and (gain is null or base is null or cue is null or gain<>base-cue or abs(gain)>3000000))
       or (sham='ok' and (real<>'ok' or sham_gain is null or abs(sham_gain)>3000000))
       or (sham<>'ok' and sham_gain is not null)
       or (real<>'ok' and (base is not null or cue is not null or gain is not null or sham<>''))
       """).fetchall()
    def query(sql, args=()):
        return db.execute(sql,args).fetchall()
    def get(where, args):
        def sums(suffix):
            n,w,t,l,total,h = query('''select count(*),sum(gain>0),sum(gain=0),sum(gain<0),
               sum(gain),sum(sham_gain) from data where '''+where+suffix,args)[0]
            return ({'n':n,'wins':w or 0,'ties':t or 0,'losses':l or 0,
               'mean':D(total)/D(100000*n) if n else None},D(total or 0)/100000,D(h or 0)/100000)
        r,R,_=sums(" and real='ok'")
        p,P,H=sums(" and real='ok' and sham='ok'")
        u,U,_=sums(" and real='ok' and sham<>'ok'")
        n,m,k=r['n'],p['n'],u['n']
        reasons={}
        for reason in ('A-history','A-rapid','B-history','B-rapid','missing'):
            reasons[reason]=sums(" and real='ok' and sham='"+reason+"'")[0]
        prior=H/m if m else None
        result=dict(total=query('select count(*) from data where '+where,args)[0][0],
                 real_status=dict(query('select real,count(*) from data where '+where+' group by real',args)),
                 all=r,paired=p,unpaired=u,
                 paired_earlier=prior,paired_contrast=(P-H)/m if m else None,
                 selection_D=U/k-P/m if m and k else None,missing_by_reason=reasons,sensitivity=None)
        if m and k:
            zero=(R-H)/k
            plus=(R-H-n)/k
            g=lambda h: (R-H-k*h)/n
            lo=max(D(-30),prior-1); hi=min(D(30),prior+1)
            result['sensitivity']=dict(zero_tip=zero,plus1_tip=plus,
                 difference_from_matched_to_zero=zero-prior,difference_from_matched_to_plus1=plus-prior,
                 full_range=[g(D(30)),g(D(-30))],matched_mean_assumption=g(prior),
                 band=[g(hi),g(lo)],negative_through_band=g(lo)<0)
        return result
    reference=json.loads(subprocess.check_output([sys.executable,'-I',str(Path(__file__).with_name('audit.py')),path],text=True))
    out={}
    for day, in query('select distinct day from data order by day'):
        s=get('day=?',(day,))
        s['directions']={pair+':'+tag:get('day=? and pair=? and tag=?',(day,pair,tag))
            for pair,tag in query('select distinct pair,tag from data where day=?',(day,))}
        compare(s,reference[day],day)
        out[day]=s
        print(day, 'N/M/U',s['all']['n'],s['paired']['n'],s['unpaired']['n'],
              'D',round(s['selection_D'],6),'paired contrast',round(s['paired_contrast'],6),
              'zero tipping',round(s['sensitivity']['zero_tip'],6))
    a=out['sw18_140']['selection_D']; b=out['sw19_241']['selection_D']
    expected=dict(selection_equal_date_mean=(a+b)/2,leave_one_date_range=sorted([a,b]),
                  directional_pass=a>0 and b>0,practical_pass=a>=1 and b>=1)
    compare(expected,reference['primary'],'primary')
    print('PASS: all date and direction counts, statuses, gains, reasons, contrasts, and sensitivity calculations match independent SQL/Decimal arithmetic.')
if __name__=='__main__': main(sys.argv[1])
