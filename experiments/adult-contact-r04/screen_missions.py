#!/usr/bin/env python3
"""Find candidate pages, not behavioral outcomes. Input: officially released mission reports.
Use source IDs from mission-sources.tsv; find any PDF filenames by SHA-256, never trust their names.
This search returns page numbers only, not locations, PDF excerpts or media.
"""
from pathlib import Path
import argparse, csv, hashlib, sys, unicodedata
import fitz

HERE = Path(__file__).resolve().parent

def canonical(s):
    return ''.join(ch for ch in unicodedata.normalize("NFKD", s.lower()) if ch.isalpha())

def read_sources():
    with (HERE/'mission-sources.tsv').open(encoding='utf8') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def candidates(pages):
    both=[j for j,(c,d) in enumerate(pages,1) if c and d]
    adjacent=[(j,j+1) for j,(a,b) in enumerate(zip(pages,pages[1:]),1)
              if ((a,b)==((True,False),(False,True)) or
                  (a,b)==((False,True),(True,False)))]
    return both,adjacent

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('cachedir', type=Path)
    args=arg.parse_args()
    sources=read_sources()
    hashes={}; lengths={int(s['bytes']) for s in sources}
    for path in sorted(args.cachedir.glob('*.pdf')):
        if path.stat().st_size in lengths:
            h=hashlib.sha256(path.read_bytes()).hexdigest()
            hashes.setdefault(h,path)
    missing=[s['report'] for s in sources if s['sha256'] not in hashes]
    if missing: raise SystemExit('Missing exact PDF for report(s): '+', '.join(missing)+'. See mission-sources.tsv for URLs.')
    out=csv.writer(sys.stdout,delimiter='\t',lineterminator='\n')
    out.writerow(['report','pages','no_searchable_text','both_names_on_page','only_one_each_on_adjacent_pages'])
    for s in sources:
        with fitz.open(hashes[s['sha256']]) as d:
            pp=[canonical(p.get_text('text')) for p in d]
        masks=[('caroline' in t,'delphine' in t) for t in pp]
        both,adj=candidates(masks)
        out.writerow([s['report'],len(pp),','.join(str(i) for i,t in enumerate(pp,1) if not t) or 'none',
                      ','.join(map(str,both)) or 'none',','.join(f'{i}-{j}' for i,j in adj) or 'none'])
if __name__=='__main__': main()
