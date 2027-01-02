"""Archive listing -> /home/user/work/data/all.csv: deployment, file, size, md5, start clock"""
import csv,sys
from front import w
W=csv.writer(open(sys.argv[1],"w"));W.writerow("deployment file size md5 clock".split())
for d in "dep01_s1 dep01_s3 dep01_s6 dep01_s7 dep02_s1 dep02_s3 dep02_s6 dep02_s7 dep02_s9_2 dep03_s1 dep03_s3 dep03_s6 dep03_s7 dep03_s9 dep04_s3 dep04_s6 dep04_s7 dep04_s9".split():
    for n,s,m in w.recordings(d): W.writerow([d,n,s,m,w.clock(n)])
