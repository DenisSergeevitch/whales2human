"""Construct direct paths, a planar image and adversarial secondary arrivals."""
import numpy as np

CONFIG=dict(speed_m_s=1500,receivers_m=[[0,0,0],[0,.12,0],[12,0,0],[12,.12,0]],
            mouths_m=[[0,2.4,0],[12,-2.4,0]],b_to_a_samples=0,
            clock_bound_samples=0,history_complete=True)
TYPES=['A','B','true_repeat_B','delayed_A','wall','third_middle','third_mirror',
       'replay_B','inverted_B','old_B','faint_B','different_B']


def draw(kind,i,real=None):
    if kind not in TYPES:
        raise ValueError(kind)
    gen=np.random.default_rng(5657+i)
    def pulse():
        h=gen.standard_normal(61)*np.hanning(61)
        h*=.7/max(abs(h))
        h[30]=1
        return h*.40
    first,second=pulse(),pulse()
    x=.015*gen.standard_normal((18000,4))
    A,B=CONFIG['mouths_m']
    def put(t,source,shape):
        centres=[]
        for k,r in enumerate(CONFIG['receivers_m']):
            when=t+round(40*sum((z-w)**2 for z,w in zip(r,source))**.5)
            x[when-30:when+31,k]+=shape
            centres.append(when)
        return centres[::2]
    if real is not None:
        if kind!='B':
            first=real
        second=real
    site=dict(A=A,delayed_A=A,wall=[27,2.4,0],third_middle=[6,12,0],
              third_mirror=[12,2.4,0]).get(kind,B)
    t0={'old_B':900,'wall':13500}.get(kind,9900)
    put(t0,A,first*(.025 if kind=='faint_B' else 1))
    shape=second if kind in ('A','B','third_middle','third_mirror','different_B') else first
    marks=put(t0 if kind=='wall' else 14700,site,-shape if kind=='inverted_B' else shape)
    return x[:,:2],x[:,2:],marks
