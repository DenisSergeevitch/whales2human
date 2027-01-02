"""The 160 encounters of T-4386: clock and recordings from 70 min before to 74 min after the call. No outcome is read."""
import csv,numpy as np
A={}
for r in csv.DictReader(open("../data/all.csv")): A.setdefault(r["deployment"],[]).append((float(r["clock"]),r["file"]))
R="/home/user/whales2human/experiments/group-turns/"
C=[];F=[]
for s in("known","new"):
    for r in csv.DictReader(open(R+s+"/encounters.csv")):
        c=float(r["clock"]);C.append([s,r["encounter"],r["deployment"],r["kind"],c])
        for t,f in A[r["deployment"]]:
            if t<c+74*60 and t+3600>c-70*60:F.append(f)
W=csv.writer(open("../data/cases.csv","w"));W.writerow("set encounter deployment kind clock".split());W.writerows(C)
F=list(dict.fromkeys(F));W=csv.writer(open("../data/case-files.csv","w"));W.writerow(["file"]);W.writerows([f] for f in F);print(len(C),len(F))
