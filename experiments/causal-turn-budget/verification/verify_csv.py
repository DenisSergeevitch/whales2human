"""Compare regenerated independent tracks against submitted CSV, without importing producer code.
Usage: python verify_csv.py ../path/to/results (run audit.py --run in this directory first)."""
from audit import *
import csv, gzip, collections
obs={'classes':['abstain','miss','early','hit','wrong','late','false']}
stats=collections.Counter(); bad=collections.Counter(); sample=[]; eps=collections.defaultdict(float)
def check(name,a,b,tol=0.):
    stats[name]+=1
    if isinstance(a,str) or isinstance(b,str):
        ok=(a==b)
    elif a is None or b is None:
        ok=(a is None and b is None) or (a is None and np.isnan(b)) or (b is None and np.isnan(a))
    elif not np.isfinite(a) or not np.isfinite(b):
        ok=(a==b or (np.isnan(a) and np.isnan(b)))
    else:
        d=abs(a-b);eps[name]=max(eps[name],float(d));ok=(d<=tol)
    if not ok:
        bad[name]+=1
        if len(sample)<15:sample.append((name,str(a),str(b)))
def num(x): return float(x) if x.strip() else np.nan
def main(directory):
    res=Path(directory);o=json.loads(Path('out.json').read_text())
    tt=json.loads((res/'thresholds.json').read_text()); paired=list(csv.DictReader((res/'paired.csv').open()))
    files=np.load('by_scene.npz'); h={k:files[k] for k in files.files}
    summaries=list(csv.DictReader((res/'metrics.csv').open()))
    cal={}
    with gzip.open(res/'calibration.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            key=tuple(row[k] for k in ('regime','scene','path','method'))
            assert key not in cal
            cal[key]=num(row['sham_max'])
    for reg in (0,1):
        for p in P:
            for m in M:check('threshold',tt[str(reg)][p][m],o[str(reg)]['training_cutoffs'][p+m],1e-12)
        for rr,p,m,t,c,s in groups(0,reg,600,1):
            vals=np.nanmax(np.abs(c[:,:, :]),axis=(1,2))
            for i,v in zip(rr,vals):
                x=cal.pop((str(reg),str(i),p,m))
                if not np.isfinite(v) and not np.isfinite(x):v=x
                check('calibration maxima',x,v,1e-12)
        # Capture producer's rows in a keyed map, detect duplicate and missing entries.
        table={}
        with gzip.open(res/f'held-{reg}.csv.gz','rt') as f:
            for r in csv.DictReader(f):
                key=(int(r['scene']),r['path'],r['method'],int(r['direction']),int(r['duration']))
                assert int(r['regime'])==reg and key not in table
                table[key]=r
        # Independently regenerate contrasts once to test maxima, emissions, eligibility and signs.
        peaks={k:np.full((900,7,2),np.nan) for k in (p+m for p in P for m in M)}
        for rr,p,m,t,c,s in groups(1,reg,900,7):
            absmax=np.nanmax(np.abs(c),axis=-1)
            key=p+m
            for j,(sign,dur) in enumerate(variants):
                mask=(s[:,None]<=t)&(t<=s[:,None]+dur)
                usable=np.isfinite(c[:,j]) & mask
                pairpeak=np.nanmax(np.where(mask,(c[:,j]-c[:,0])*sign,np.nan),axis=1) if sign else np.full(len(rr),np.nan)
                peaks[key][rr,j,0]=absmax[:,j]
                peaks[key][rr,j,1]=pairpeak
                own=h[f'{reg}/{key}/code'];clown=h[f'{reg}/{key}/time']
                com=h[f'{reg}/common_{key}/code'];clcom=h[f'{reg}/common_{key}/time']
                for ix,i in enumerate(rr):
                    r=table.pop((i,p,m,sign,dur))
                    check('onset',s[ix],int(r['s']))
                    check('nticks',(t[ix]<=90).sum(),int(r['nticks']))
                    check('valid ticks',np.isfinite(c[ix,j]).sum(),int(r['valid']))
                    check('in-event ticks',int(usable[ix].sum()) if sign else 0,int(r['in_event']))
                    check('absolute peak',absmax[ix,j],num(r['maxabs_deg']),1e-12)
                    check('signed paired peak',pairpeak[ix],num(r['peak_paired_deg']),1e-12)
                    for name,cc,cl,col in [('own',own,clown,'emitted'),('common',com,clcom,'common')]:
                        check(name+' outcome',obs['classes'][cc[i,j]],r['outcome' if name=='own' else 'common_outcome'])
                        et=cl[i,j]
                        check(name+' time',int(et) if et!=999 else -1,int(r[col+'_t']))
                        v=int(np.sign(c[ix,j,np.where(t[ix]==et)[0][0]])) if et!=999 else 0
                        check(name+' sign',v,int(r[col+'_sign']))
        assert not table
        for row in paired:
            if int(row['regime'])!=reg:continue
            co=o[str(reg)]['ms_comparisons'][row['D']+'/'+row['contrast']]
            for cname,k,ix in [('sensitivity_diff','sens_diff',0),('sens_lo','sens_ci',0),('sens_hi','sens_ci',1),('sham_diff','fa_diff',0),('sham_lo','fa_ci',0),('sham_hi','fa_ci',1)]:
                val=co[k][ix] if 'ci' in k else co[k]
                check('paired contrasts/CI',val,float(row[cname]),5e-9)
        for r in summaries:
            if int(r['regime'])!=reg:continue
            m=r['method'];p=r['path'];d=int(r['D']);sign=int(r['sign']);key=p+m;k=('' if r['cutoff']=='own' else 'common_')+key
            gs=[j for j,(ss,dd) in enumerate(variants) if dd==d and (not sign or ss==sign)]
            lab=h[f'{reg}/{k}/code']; null=lab[:,0];fa=(null==6);cl=lab[:,gs];hit=cl==3;alarm=cl>=2
            cov=h[f'{reg}/{k}/eligible'][:,gs];clk=h[f'{reg}/{k}/time'][:,gs];on=h[f'{reg}/onset']
            latency=(clk-on[:,None])[hit]
            n=cl.size;ng=len(gs); falses=int(fa.sum()); n_plant_alert=int(alarm.sum()); z=int(hit.sum());den=n_plant_alert+ng*falses
            peak=peaks[key][:,gs,:]
            pred={'shams':len(null),'false':falses,'null_no_valid':int((null==0).sum()),'plants':n,'hit':z,'early':int((cl==2).sum()),'wrong':int((cl==4).sum()),'late':int((cl==5).sum()),'miss':int((cl==1).sum()),'abstain':int((cl==0).sum()),'on_time_unconditional':z/n,'covered_plants':int(cov.sum()),'hits_per_covered':z/cov.sum() if cov.sum() else np.nan,'valid_ticks':ng*h[f'{reg}/{k}/valid_ticks'].sum(),'scheduled_ticks':ng*h[f'{reg}/{k}/all_ticks'].sum(),'PPV_50':z/den if den else np.nan,'PPV_10':z/(n_plant_alert+9*ng*falses) if den else np.nan,'latency_median_s':np.median(latency) if len(latency) else np.nan,'latency_p90_s':np.quantile(latency,.9) if len(latency) else np.nan,'median_observed_abs_peak':np.nanmedian(peak[:,:,0]),'median_signed_paired_peak_during_event':np.nanmedian(peak[:,:,1]),'peak_pairs_available':int(np.isfinite(peak[:,:,1]).sum()),'both_alert':int((alarm&fa[:,None]).sum()),'plant_only':int((alarm & ~fa[:,None]).sum()),'sham_only':int((~alarm&fa[:,None]).sum()),'neither':int((~alarm&~fa[:,None]).sum())}
            for k,val in pred.items():check('aggregate '+k,val,num(r[k]),5e-7 if k in ['latency_median_s','latency_p90_s'] else 5e-9)
    assert not cal
    report={'matched_check_count':sum(stats.values())-sum(bad.values()),'attempted':dict(stats),'failures':dict(bad),'failure_examples':sample,'max_abs_error':dict(eps)}
    Path('comparison.json').write_text(json.dumps(report,indent=2))
    print(report)
    if bad: sys.exit(1)
if __name__=='__main__':main(sys.argv[1])
