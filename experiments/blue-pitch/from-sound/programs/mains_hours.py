# Is the hum tied to the power grid or to the recorder's own clock? A tone made from the recorder's clock would stand at the same bin in every hour; grid hum wanders by some 0.02 Hz.
import numpy as np
d=np.load('data/mains.npz');yr=np.array([int(n[:4]) for n in d['names']]);f=np.fft.rfftfreq(32768,1/250.);ff=f[(f>=56)&(f<=64)];R=d['b60']
s=np.array([np.convolve(r-np.median(r),np.ones(3)/3,'same') for r in R]);far=np.abs(ff-60)>.5;sd=s[:,far].std(1);near=np.abs(ff-60)<.15
z=s[:,near].max(1)/sd;p=ff[near][s[:,near].argmax(1)];ok=z>6
print('step of the spectrum %.4f Hz; hours with a line of more than 6 times the scatter within 0.15 Hz of 60: %d of %d'%(f[1],ok.sum(),len(ok)))
c=[s[:,np.abs(ff-q)<.15].max(1)/sd for q in(57.5,58.5,61.5,62.5)];print('the same at 57.5, 58.5, 61.5, 62.5 Hz:',[int((k>6).sum()) for k in c])
print('place in those hours: median %.3f, standard deviation %.3f Hz, from %.3f to %.3f; different places %d'%(np.median(p[ok]),p[ok].std(),p[ok].min(),p[ok].max(),len(set(p[ok]))))
print('by year',{int(y):(int(ok[yr==y].sum()),round(float(np.median(p[ok&(yr==y)])),3)) for y in sorted(set(yr)) if ok[yr==y].any()})
