"""Offline replay of a published field-evidence audit, not a reconstruction of raw media."""
from collections import Counter
from fractions import Fraction
import csv
import json
from pathlib import Path
D = Path(__file__).resolve().parent


def rows(name):
    with (D / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def role_counterexample():
    # Illustrative mathematics only: no numbers below describe a real animal.
    # Identical separation before/after a cue at 0, touch at +6. In one world
    # the receiver swims toward a stationary caller. In the other, the caller
    # swims toward a stationary receiver; even realized contact times agree.
    for t in (Fraction(i, 8) for i in range(-40, 121)):
        u = min(Fraction(1), max(Fraction(0), (t-2)/4))
        s = 3*u*u - 2*u*u*u
        a1, b1 = 0, 1-s
        a2, b2 = s, 1
        assert b1-a1 == b2-a2 and (a1==b1)==(t>=6)
        assert (b1<1)==(t>2) and b2==1
    return 'same separation / different moving whale (illustration only)'


def contact_allocation(facts):
    nD=int(facts['ipi_named_Delphine']); nC=int(facts['ipi_named_Caroline']); nU=int(facts['ipi_unassigned'])
    f=int(facts['contact_type_fluke_belly']); g=int(facts['contact_type_genital_genital'])
    def split(count):
        return [(d,count-u-d,u) for u in range(min(nU,count)+1)
                for d in range(count-u+1)]
    def smallest(delta,max_shared):
        # x and y count (D,C,unknown) in each type; z counts shared codas.
        return min(x[0]+y[0]-z[0] for x in split(f) for y in split(g)
                   if max(abs(x[0]-x[1]),abs(y[0]-y[1]))<=delta
                   for k in range(max_shared+1) for z in split(k)
                   if all(z[j]<=min(x[j],y[j]) and x[j]+y[j]-z[j]<=cap
                          for j,cap in enumerate((nD,nC,nU))))
    lower=[smallest(delta,0) for delta in (0,1,2)]
    duplicates=[smallest(0,k) for k in (0,1,2)]
    assert lower==[4,3,2] and duplicates==[4,3,2]
    return {'distinct_D_contact_codas_at_least_for_within_category_imbalance_0_1_2':lower,
            'first_touch_no_later_than_end_of_D_coda_rank':[nD-m+1 for m in lower],
            'minimum_distinct_D_if_equal_counts_but_0_1_2_double_counted_codas':duplicates}



def summary():
    facts = {r['field']: r['value'] for r in rows('focal-facts.tsv')}
    num = lambda k: int(facts[k])
    n = num('focal_codas'); unknown = num('ipi_unassigned')
    named = num('ipi_named_Delphine')+num('ipi_named_Caroline')
    assert named + unknown == n
    marker = num('most_frequent_nine_click_calls')
    genital = num('contact_type_genital_genital'); fluke = num('contact_type_fluke_belly')
    # Bound each contact separately; no assumption that the two categories
    # exclude each other and no claim that the lower bounds name different calls.
    def min_outside(k,cap):
        return min(k-i for i in range(k+1) if 0<=i<=cap and 0<=k-i<=n-cap)
    lower = [min_outside(marker,x) for x in (genital,fluke,unknown)]
    assert lower == [1,3,4]
    assert facts['first_coda_speaker']=='Delphine' and facts['first_coda_relative_to_touch']=='before'
    assert facts['first_Caroline_approach_onset']=='NA' and facts['focal_first_touch_clock']=='NA'
    assert 0 < num('selected_recordings') <= num('with_codas') <= num('pair_recordings')
    mf=rows('mission-sources.tsv'); screen=rows('screen-pages.tsv'); human=rows('page-review.tsv')
    assert len({r['report'] for r in mf})==len(mf)==9
    assert {r['report'] for r in mf} == {r['report'] for r in screen}
    candidates={(r['report'], v) for r in screen for key in ('both_names_on_page','only_one_each_on_adjacent_pages') for v in r[key].split(',') if v and v!='none'}
    labels={(r['report'],r['pdf_page']):r['evidence_level'] for r in human}
    assert set(labels)==candidates and len(labels)==len(human)
    es=rows('episode-evidence.tsv')
    assert len(es)==len({r['id'] for r in es})
    assert all(labels[(r['report'],p)]=='named_dyad' for r in es for p in r['pdf_page'].split('-'))
    onsets=[r for r in es if r['coda_end_to_motion_seconds']!='NA']
    starts=[(r['date'], r['mover_toward_partner']) for r in es if r['mover_toward_partner'] in {'Caroline','Delphine'}]
    assert starts==[('2023-03-01','Delphine'),('2023-06-09','Delphine')] and not onsets
    return {'reports':len(mf),'pages':sum(int(r['pages']) for r in screen),'single_page_hits':sum('-' not in p for _,p in candidates),'adjacent_hits':sum('-' in p for _,p in candidates),'human_page_labels':dict(sorted(Counter(labels.values()).items())),'dated_contexts':len(es),'dates':len({r['date'] for r in es}),'named_joiner_dates':starts,'focal_total_assigned_unknown':[n,named,unknown],'recordings_without_codas_not_matched_windows':num('pair_recordings')-num('with_codas'),'nine_click_bounds_outside_genital_outside_fluke_named':lower,'cue_to_receiver_motion_times':len(onsets),'matched_risk_difference':None,'conditional_contact_bounds':contact_allocation(facts),'role_counterexample':role_counterexample()}

if __name__=='__main__': print(json.dumps(summary(),indent=2,sort_keys=True))
