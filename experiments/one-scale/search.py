"""Which pages count?  git show f474e4808:LOG.md > LOG-f474.md ; python3 -I search.py LOG-f474.md WHALE_TESTS_OF_T2763
Whales, part 1: the 60 tests of T-2763 (all from theories/failed/, found by its written search). Kept if the cue is a CALL.
Whales, part 2: the same words, now for theories/current/ and discoveries/: dated LOG rows with two counts "a/b" or "a of b".
Every page found was read in the log, and in doubt on its own page. The reason it is in or out stands here."""
import csv, os, re, sys
NUM = r'(\d[\d,]*)\s*(?:/|of|out of)\s*(\d[\d,]*)'
JOIN = r'(?:[^|/]{0,40}?)\b(?:vs\.?|v|versus|against|and|to|but|slower|than|compared with)\b(?:[^|/]{0,40}?)'
PAT = re.compile(r'(?<![\d/.-])' + NUM + JOIN + r'(?<![\d/.-])' + NUM, re.I)
here = os.path.dirname(os.path.abspath(__file__)); IN = {(r['folder'], r['page']): r['test'] for r in csv.DictReader(open(os.path.join(here, 'whales.csv'), encoding='utf-8'))}
old = {r['page'] for r in csv.DictReader(open(sys.argv[2], encoding='utf-8'))}; kept = sorted(p for p in old if ('failed', p) in IN); gone = sorted(old - set(kept))
print(f'Part 1, theories/failed/: {len(old)} pages in the list of T-2763, {len(kept)} kept')
print(f'out, the cue is a feeding buzz, hunting clicks, a depth or a stroke, not a call: {len(gone)}\n ', ' '.join(gone))
print('added by hand, not in that list:', ' '.join(sorted(p for f, p in IN if f == 'failed' and p not in old)) or 'none')
found = set()
for l in open(sys.argv[1], encoding='utf-8').read().split('\n'):
    m = re.findall(r'\((theories/current|discoveries)/([\w-]+)\.md', l)
    if not re.match(r'\| 20\d\d-', l) or not m: continue
    c = [tuple(int(v.replace(',', '')) for v in x.groups()) for x in PAT.finditer(re.sub(r'\]\([^)]*\)', ']', l))]
    if any(a <= b and x <= y and b >= 4 and y >= 4 for a, b, x, y in c): found.add((m[0][0].split('/')[-1], m[0][1]))
WHY = {'the act belongs to two or more whales, or the calls include the listener\'s own': 'chorus-dive joint-quiet conductor paired-descent paired-turns pair-motion joint-silence',
       'no two groups of cases with and without the call (before and after, two rules, a rate or a hazard)': 'heard-coda content-match join-witness matched-join-witness reply-source quorum-descent prolong wearer-join may-wearer-join may-own-cycle remote-shortage own-tag-reply off-beat-join tempo-following spectral-imitation first-beat voice-dependence reply-bend',
       'the split is by the listener\'s own rhythm or move, or by what it did before': 'warning-expiry companion-regular fourth-cross recipient-sex',
       'an earlier or smaller form of a test that is in (T01, T-2637)': 'one-minute-departure silent-repeat',
       'the next act never varied, or fewer than ten cases': 'vowel-match calf-path paired-pull split-switch-small',
       'the cue is a feeding buzz, hunting clicks or a movement': 'buzz-bin buzz-start-credit buzz-vertical-retreat layer-stay shallow-search stroke-high first-burst peak-position donor-timing s09-buzz-approach dive-phase shared-search before-joining'}
why = {p: k for k, s in WHY.items() for p in s.split()}
print(f'\nPart 2, theories/current/ and discoveries/: {len(found)} pages found, {sum(k in IN for k in found)} kept')
print('kept but not found by the words:', ' '.join(sorted(p for f, p in IN if f != 'failed' and (f, p) not in found)) or 'none')
for k in WHY: q = sorted(p for f, p in found if (f, p) not in IN and why.get(p) == k); print(f'out, {k}: {len(q)}\n ', ' '.join(q))
q = sorted(p for f, p in found if (f, p) not in IN and p not in why); print(f'out, no test of what another whale does after a call (measuring, names, endings, clocks, the caller itself): {len(q)}\n ', ' '.join(q))
