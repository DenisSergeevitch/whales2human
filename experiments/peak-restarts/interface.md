# Private comparison tables

Optional output from audit.py. Run from the repository root with an empty output directory. Keep the tables local.

```sh
python3 -IB experiments/peak-restarts/audit.py experiments/who-clicks --out "$DATA"
```

Times are in ms as exact fractions in Python str(Fraction) form, printing an integer if the denominator is one. All tables are comma-separated, first line header. Compare by keys, regardless of row order.

* projections.csv.gz columns line,i,r,p,h15,h30 per successful projection on a member of an eligible train pair. line is voices CSV line starting at 2, i is 1-based index into that line's anchor list, r is A1 etc, p is interpolated projected arrival relative to that minute start. h15 and h30 are counts within 1.5 and 3 ms inclusive respectively.
* pairs.csv.gz columns a,b,i,j,r,p,q,h,k for all local pairs with two projections on r, all three local separations >=60 ms, and projected gap [6,150] ms inclusive (keep even in-between gaps). a<b are voices line numbers, i,j 1-based anchor indices at a,b. p,q are predicted times relative to the minute start in same order. h,k are counts within 1.5 ms at each respective target list. See h30 in projections.csv.gz or use file below for 3 ms counts.
* trials.csv.gz columns mode,a,b,i,j,r,arm,h,k,matched. mode M=main, S=sensitivity 3 ms, F=false, N=narrow wide [34,54], B=drop B3 as a target before 11 December 2023 10:00 UTC. The post hoc X summary restricts B further by excluding early site B rows. arm C or W. h,k counts at mode tolerance radius on lists a,b. matched 1 if both arms present on any targets of the same a,b,i,j in this mode, else 0. All qualifying comparisons included, no matching prerequisite.
* witnesses.csv.gz columns f,r,x,y, each distinct printed times pair with 0.2 <= gap <29.7. f=int(time)//600 (not multiplied by 600), r receiver, x,y ms relative to file start. From all raw decisive records without any train filters.
* phases.csv.gz columns f,r,width per sensor-file with at least one printed mark, width=length of compatible set in ms (10000 if unconstrained).
* bounds.csv.gz columns mode,matched,f,r,n,m,free,hits for each nonempty set of close trials. M and S only. matched=0 for all close trials, 1 for matched subset. n=N, m=M with empirical constraints, free=M without observed constraints, hits=observed double-hit count.
* events.csv.gz columns mode,a,b,i,j,c,c2,w,w2 for each matched pair where c,w are counts of close and wide receiver trials, c2,w2 are their respective double-hit counts.
