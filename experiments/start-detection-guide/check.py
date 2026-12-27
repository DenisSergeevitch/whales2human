"""Offline verification of the guide's numerical examples. Python 3.10+."""
import csv
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
inputs = Path(sys.argv[1])
with (here/'pages.tsv').open(encoding='utf-8',newline='') as f:
    sources = list(csv.DictReader(f,delimiter='\t'))

# A directory of local Markdown files named by PR number suffices. No downloads here.
for row in sources:
    pr = row['pr']
    lines = (inputs/(pr+'.md')).read_text(encoding='utf-8').splitlines()
    for check in row['anchors'].split(';'):
        number,*tokens = check.split()
        line = lines[int(number)-1]
        for token in tokens:
            if token not in line:
                raise ValueError(f'Check {pr}.md line {number} for {token}')
    print(pr, 'verified lines', *(x.split()[0] for x in row['anchors'].split(';')))

print('reports',len(sources))
print('v3 seed 137 recall %, distinct and occurrences',round(100*141/168,2),round(100*173/231,2))
print('paired start gains pp May and Remote',round(100*(65-61)/99,2),round(100*(77-67)/124,2))
absent, recovered, swapped = 24+20,10+25,0+2
if (99-65)+(124-77) != absent+recovered+swapped:
    raise ValueError('Failure partition')
print('failed pairs',absent+recovered+swapped,'missing, recovered with key, swapped',absent,recovered,swapped)
print('83031 kept / placed and kept / marked %', round(100*14/17,2),round(100*14/36,2))
print('84015 rule and stricter rule, % of placed',round(100*28/60,2),round(100*12/60,2))
print('81019 misses, including inside [330,510)',73-23,7-1)
print('84015 cross-pair support minus 3-4 pp',100*(39-39)/60)
