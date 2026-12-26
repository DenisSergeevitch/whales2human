"""does the noise between the clicks stand still? For every 30 s the mean direction of the noise in a band, from the imaginary parts of the cross spectra (the net flow of sound past the array).
A recorder that turns would carry this direction along at the same rate as the whales."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,track
def flow(N,S,up,lo,hi,fs=8000,n=512):
    """per window: bearing (deg), height (deg) and strength (0 to 1) of the net flow. N: windows x frequencies x 4 x 4, C_ab = mean F_a conj(F_b)"""
    f=np.fft.rfftfreq(n,1/fs); b=(f>=lo)&(f<=hi); O=[]
    for C in N:
        D=[]
        for a in (0,1,3): D.append((-np.imag(C[b,a,2])/(2*np.pi*f[b])).sum()/np.sqrt(np.real(C[b,a,a]).sum()*np.real(C[b,2,2]).sum()))   # mean delay of hydrophone a against the corner, weighted with the power
        v=-np.array(D)@track.root(S).T; w=track.frame(up)@v; O.append((np.degrees(np.arctan2(w[1],w[0])),np.degrees(np.arcsin(np.clip(w[2]/np.linalg.norm(w),-1,1))),np.linalg.norm(w)))
    return np.array(O)
if __name__=='__main__':
    import json,glob,pandas as pd; J=json.load(open(sys.argv[1])); np.set_printoptions(linewidth=200,precision=0,suppress=True)
    for r in open(sys.argv[2]).read().split():
        j=J[r[:7]]; S,up=np.array(j['S']),np.array(j['up']); N=np.load(f'data/clk/{r}.noise.npy')
        if N.shape[1]!=257: continue
        for lo,hi in ((40,150),(150,400),(400,900)): o=flow(N,S,up,lo,hi); print(r,lo,hi,'strength %.2f height %.0f'%(np.median(o[:,2]),np.median(o[:,1])),o[::4,0])
