"""Compare the independent case selections and direct least-squares losses."""
import json, sys
a=json.load(open(sys.argv[1]))["endpoints"]
b=json.load(open(sys.argv[2]))
m=0.
for typ, tasks in b.items():
    for name,z in tasks.items():
        v=a[name] if typ=="primary" else a[name]["exclude_sw061b00"]
        assert z["case_sha256"]==v["case_sha256"],name
        assert z["cases"]==v["cases"] and z["dates"]==v["dates"],name
        if "baseline" in z:
            assert len(v["date_scores"])==len(z["baseline"])==len(z["added"])
            for row,k,l in zip(v["date_scores"],z["baseline"],z["added"]):
                assert row[0]==k[0]==l[0],name
                m=max(m,abs(row[2]-k[1]),abs(row[3]-l[1]))
assert m<1e-9,m
print("All case digests match; maximum absolute date-loss discrepancy:",m)
