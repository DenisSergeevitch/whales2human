"""Count peaks in one clouded coda using neighboring worksheet calls alone."""
import csv, ctypes as C, ctypes.util, sys
from pathlib import Path
from hashlib import sha256
from scipy import signal,ndimage
import numpy as np
import xlrd
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
root=Path(sys.argv[2])
F=60000

def save(n,z):
    with (out/(n+'.csv')).open("w") as f:
        w=csv.DictWriter(f,fieldnames=z[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(z)

def audio(f):
    lib=C.CDLL(ctypes.util.find_library("sndfile"))
    class Info(C.Structure):
        _fields_=[('frames',C.c_int64)]+[(s,C.c_int) for s in ('fs','channels','format','sections','seekable')]
    info=Info()
    lib.sf_open.argtypes=[C.c_char_p,C.c_int,C.POINTER(Info)];lib.sf_open.restype=C.c_void_p
    lib.sf_readf_short.argtypes=[C.c_void_p,C.POINTER(C.c_int16),C.c_int64];lib.sf_readf_short.restype=C.c_int64
    lib.sf_close.argtypes=[C.c_void_p]
    handle=lib.sf_open(bytes(f),16,C.byref(info))
    assert handle and info.fs==F and info.channels==1
    x=np.empty(info.frames,dtype=np.int16)
    n=lib.sf_readf_short(handle,x.ctypes.data_as(C.POINTER(C.c_int16)),info.frames)
    assert n==len(x)
    lib.sf_close(handle)
    return x.astype(float)/32768

for line in Path(__file__).with_name('inputs.sha256').read_text().splitlines():
    h,n=line.split()
    assert sha256((root/n).read_bytes()).hexdigest()==h
name='sw140b_Coda_25'
tab=xlrd.open_workbook(str(root/(name+'.xls'))).sheet_by_index(0)
ticks={j+1:np.array([round(u*F) for u in tab.row_values(j)[4:] if u!='']) for j in range(1,tab.nrows)}
focal={j+1:int(tab.cell_value(j,1)) for j in range(1,tab.nrows)}
raw=audio(root/(name+'.flac'))
y=signal.sosfiltfilt(signal.butter(4,[3000,20000],btype='bandpass',fs=F,output='sos'),raw)
p=ndimage.uniform_filter1d(y*y,15)
def db(u):return round(10*np.log10(p[u]),3)
def center(q):return int(q-120+np.argmax(p[q-120:q+121]))
centers={j:[center(q) for q in t] for j,t in ticks.items()}
marks=np.array([(q,j,i) for j in ticks for i,q in enumerate(ticks[j])])
def norm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-14)
def maxcorr(peak,w=30):
    refs=np.array([centers[11],centers[10]])
    ref=norm(y[refs[:,:,None]+np.arange(-w,w)])
    test=norm(np.lib.stride_tricks.sliding_window_view(y[peak-w-24:peak+w+24],2*w))
    return np.abs(test@ref.transpose(0,2,1)).max(axis=1)
def info(peak):
    q,j,i=marks[np.argmin(abs(marks[:,0]-peak))]
    delta=(peak-q)/60
    a,b=maxcorr(peak)
    diff=max(a)-max(b)
    r=dict(sample=peak,s=round(peak/F,7),db=db(peak),near=j,click=i+1,delta_ms=round(delta,4),
           row11=round(max(a),5),row10=round(max(b),5),diff=round(diff,5),
           matches=sum(a>=.75),pass3=int(abs(delta)>3 and max(a)>=.75 and diff>=.15))
    for w in [18,45,60]:
        a,b=maxcorr(peak,w)
        r['r11_'+str(w)]=round(max(a),4)
        r['r10_'+str(w)]=round(max(b),4)
    return r
pk=signal.find_peaks(p,height=10**(-3.5),distance=120)[0]
left=ticks[10][0]-30000;right=ticks[10][-1]+30000
details=[info(peak) for peak in pk if left<=peak<=right]
save('peaks',details)
print('target',len(details))
for row in details:
    if abs(row['delta_ms'])>3:print(' '.join(str(v) for v in row.values()))
print('pass counts',[(k,sum(r['pass3'] and abs(r['delta_ms'])>k for r in details)) for k in (3,5,10,15)])
ctrl=[]
for peak in pk:
    if not 120<=peak<len(y)-120 or min(abs(peak-marks[:,0]))<=180 or left<=peak<=right: continue
    a,b=maxcorr(peak)
    if max(a)>=.75 and max(a)-max(b)>=.15:ctrl.append(info(peak))
save('controls',ctrl)
print('other matches',len(ctrl))
for row in ctrl:
    if 18<row['s']<42:print(' '.join(str(v) for v in row.values()))
