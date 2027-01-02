"""own copies of the two sound readers, under their own names, with the 64-bit sum"""
import sys, importlib.util, functools, numpy as np
from scipy.signal import butter
E="../../"
def load(name,path):
    s=importlib.util.spec_from_file_location(name,E+path); m=importlib.util.module_from_spec(s); sys.modules[name]=m; s.loader.exec_module(m); return m
import mended, sys
was=sys.modules.get("whale"); gulf=load("cat_gulf","gulf-fast-start/whale.py"); sys.modules["whale"]=gulf
pacific=load("cat_pacific","own-clicks/pacific.py")
if was is not None: sys.modules["whale"]=was
gulf._energy=mended.right
def sea(d): return gulf if d[:3]=="dep" else pacific
@functools.lru_cache(None)
def files(d): w=sea(d); return {w.stamp(n):(n,s) for n,s,*_ in w.recordings(d)}
HIGH={w.F4:butter(4,2500,btype="high",fs=w.F4,output="sos").astype("f4") for w in (gulf,pacific)}
def flat(x,w):
    y=w._thin(np.concatenate([np.zeros(28,"f4"),x.astype("f4"),np.zeros(28,"f4")]),w.THIN,w.Q); gulf._high(y,HIGH[w.F4]); y[:200]=0; return y
