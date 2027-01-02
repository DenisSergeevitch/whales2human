"""wind.py [OUT.csv.gz]: hourly wind of ERA5 at ten public places of recorders, asked from Open-Meteo one place at a time. The table wind.csv.gz was made this way on 25 December 2026.
Contains modified Copernicus Climate Change Service information; data by Open-Meteo.com, CC BY 4.0"""
import sys,time,gzip,urllib.request
Q='https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s&start_date=%s&end_date=%s&hourly=wind_speed_10m,wind_gusts_10m,pressure_msl&wind_speed_unit=ms&models=era5&format=csv'
P=[('MC',28.846,-88.465,0),('GC',27.557,-91.167,0),('DT',25.531,-84.633,0),('A',28.387,-89.685,1),('B',28.011,-89.674,1),('C',27.643,-89.242,1),('D',27.868,-89.42,1),('E',28.660,-88.830,1),('F',28.180,-88.835,1),('G',28.491,-89.258,1)]
SPAN=(('2010-05-01','2017-08-01'),('2018-05-01','2020-10-31'))
def table(texts):
    """texts: name to the reply. One row an hour, wind at 10 m in m/s, blank where a place was not asked"""
    T={n:{c[0]:c[1] for c in (l.split(',') for l in t.split('\n')) if len(c)>=4 and c[0][:2]=='20'} for n,t in texts.items()}; H=sorted(set().union(*T.values())); N=[p[0] for p in P]
    return '\n'.join(['utc_hour,'+','.join(N)]+[h+','+','.join(T[n].get(h,'') for n in N) for h in H])+'\n'
def write(path,s):
    with open(path,'wb') as f, gzip.GzipFile('','wb',9,f,0) as g: g.write(s.encode())
if __name__=='__main__':
    R={}
    for n,a,b,k in P: R[n]=urllib.request.urlopen(Q%(a,b,*SPAN[k]),timeout=120).read().decode(); time.sleep(3)
    write(sys.argv[1] if len(sys.argv)>1 else 'wind.csv.gz',table(R))
