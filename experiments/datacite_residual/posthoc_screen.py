"""POST HOC, 2026-12-26, after the second review. What was screened, what was dropped and by which rule.

enumerate.py, residual.py and their outputs are unchanged. Inputs: the committed out/residual.tsv, the enumeration
records.jsonl, and hand-screen.tsv, which a person or agent wrote by reading the 37 records (manual step).
1. Checks that hand-screen.tsv lists exactly the strict candidates and counts the reasons.
2. Counts, for the other residual records, which part of the frozen filter dropped them.
3. Counts titles that name a whale, dolphin, porpoise, narwhal, beluga, cetacean or DTAG.
4. Searches the full metadata of the unscreened records for wording about a second tagged animal, which the
   frozen TWO term did not cover, and lists every hit (out/posthoc_second_animal.tsv).

Usage: python3 -I posthoc_screen.py --records records.jsonl --out OUTDIR
"""
import argparse
import collections
import csv
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CETACEAN = re.compile(r'whale|dolphin(?!\s?fish)|porpoise|narwhal|beluga(?! TIR)|orcinus|odontocet|cetacea|dtag|delphinid|'
                      r'tursiops|franciscana', re.I)
SPECIES = r'(?:whales|dolphins|porpoises|narwhals|belugas|males|females|individuals|animals|tags|dtags|tagged)'
SECOND = re.compile(r'\b(?:second|2nd)\s+(?:available\s+)?(?:d-?tag|tag|tagged)\b|\bboth\s+(?:tagged\s+)?' + SPECIES +
                    r'\b|\btagged\s+(?:pairs?|companions?|partners?|group)\b|\balliance\b|\bcompanions?\b|'
                    r'\b(?:two|three|four|five|six|several)\s+(?:tagged\s+)?' + SPECIES + r'\b|\bcal(?:f|ves)\b|'
                    r'\b(?:simultaneous|concurrent)ly\s+(?:tag|deploy)\w*', re.I)


def clean(r):
    t = ' '.join(r['titles'] + r['descriptions'] + r['subjects'])
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--records', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    enum = {}
    for line in open(a.records):
        r = json.loads(line)
        enum[r['doi']] = r
    with open(os.path.join(HERE, 'out', 'residual.tsv')) as f:
        res = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    with open(os.path.join(HERE, 'hand-screen.tsv')) as f:
        hand = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    strict = [r for r in res if r['strict'] == '1']
    rest = [r for r in res if r['strict'] != '1']
    assert sorted(h['doi'] for h in hand) == sorted(r['doi'] for r in strict), 'hand-screen.tsv does not match'
    out = {'label': 'post hoc, after the second review', 'residual': len(res)}
    out['screened_by_hand'] = {
        'records': len(hand), 'by_subject': dict(collections.Counter(h['concerns'] for h in hand)),
        'records_failing': dict(sorted(collections.Counter(u for h in hand for u in h['fails'].split()).items())),
        'with_no_failed_criterion': sum(not h['fails'].strip() for h in hand)}
    dropped = [r for r in rest if r['candidate'] != '1']
    miss = collections.Counter()
    for r in dropped:
        lack = [k.upper() for k in ('sound', 'two', 'move') if r[k] != '1']
        miss['no ' + ', no '.join(lack) if lack else 'title excluded only'] += 1
    out['not_screened'] = {
        'records': len(rest), 'dropped_by_keyword_filter': len(dropped),
        'candidates_without_strict_term': len(rest) - len(dropped),
        'dropped_by_missing_terms': dict(sorted(miss.items(), key=lambda x: (-x[1], x[0]))),
        'dropped_lacking_SOUND': sum(r['sound'] != '1' for r in dropped),
        'dropped_lacking_TWO': sum(r['two'] != '1' for r in dropped),
        'dropped_lacking_MOVE': sum(r['move'] != '1' for r in dropped),
        'dropped_with_excluded_title': sum(r['excluded'] == '1' for r in dropped)}

    def named(rows):
        hit = [r for r in rows if CETACEAN.search(r['title'])]
        return {'records': len(hit), 'distinct_titles': len({r['title'] for r in hit})}

    out['titles_naming_cetacean_or_dtag'] = {
        'enumeration': sum(bool(CETACEAN.search(' '.join(r['titles']))) for r in enum.values()),
        'residual': named(res), 'screened': named(strict), 'not_screened': named(rest),
        'not_screened_and_dropped_by_filter': named(dropped)}
    out['residual_distinct_titles'] = len({r['title'] for r in res})
    rows = []
    for r in rest:
        t = clean(enum[r['doi']])
        if not CETACEAN.search(t):
            continue
        words = sorted({m.group(0).lower() for m in SECOND.finditer(t)})
        if words:
            lack = [k.upper() for k in ('sound', 'two', 'move') if r[k] != '1']
            rows.append((r['doi'], ', '.join(lack) or '-', '; '.join(words), r['title']))
    with open(os.path.join(a.out, 'posthoc_second_animal.tsv'), 'w') as f:
        f.write('doi\tfilter_terms_missing\twording\ttitle\n')
        for x in rows:
            f.write('\t'.join(x) + '\n')
    out['second_animal_wording_in_unscreened'] = {'records': len(rows), 'distinct_titles': len({x[3] for x in rows})}
    with open(os.path.join(a.out, 'posthoc_screen.json'), 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
