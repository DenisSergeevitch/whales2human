"""Post-score chronology and exact full-vector overlap sensitivity; not frozen gates."""
import json,sys
import numpy as np
from score import parse,decode,summary

rows,flow=parse(sys.argv[1])
def run(data,block_exact=False):
    scored=[];removed=0
    for y in sorted(set(r[1] for r in data)):
        test=[r for r in data if r[1]==y];train=[r for r in data if r[1]!=y]
        if block_exact:
            # original seconds to nearest nanosecond; exclude complete-vector matches across year.
            key=lambda r:(r[2],tuple(np.round(r[4]*r[5],9)))
            keys={key(r) for r in test};before=len(train)
            train=[r for r in train if key(r) not in keys];removed+=before-len(train)
        scored.extend(decode(train,test))
    s=summary(scored,"year")
    s["removed_training_rows_across_folds"]=removed
    return s
print(json.dumps({"through_2010":run([r for r in rows if r[1]<=2010]),
                  "exclude_exact_cross_year_vectors":run(rows,True)},indent=2,sort_keys=True))
