"""Sheets of six moments for readers who do not know year, source or score. The numbers on the pitch axis are moved by a hidden amount for each moment."""
import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.signal import spectrogram
def sheet(items,out):
    """items: (label, x at 250 Hz, second of the moment in x, hidden shift in Hz)"""
    fig=plt.figure(figsize=(19,13));gs=fig.add_gridspec(4,3,height_ratios=[1,1.75,1,1.75],hspace=.28,wspace=.12,left=.03,right=.99,top=.97,bottom=.03)
    for k,(lab,x,t,sh) in enumerate(items):
        a=int((t-22)*250);b=int((t+34)*250);y=np.zeros(b-a);c,d=max(0,a),min(len(x),b);y[c-a:d-a]=x[c:d];r0=2*(k//3)
        for j,(n,hop,lo,hi) in enumerate(((512,64,8,104),(512,32,34,55))):
            F,T,P=spectrogram(y,250,window='hann',nperseg=n,noverlap=n-hop,nfft=4096);q=(F>=lo)&(F<=hi);L=10*np.log10(P[q]+1e-6);L-=np.percentile(L,40,axis=1,keepdims=True)
            z=fig.add_subplot(gs[r0+j,k%3]);z.pcolormesh(T-22,F[q]+(sh if j else 0),L,vmin=0,vmax=24 if j else 20,cmap='magma',rasterized=True);z.plot([0,0],[lo+(sh if j else 0),lo+(sh if j else 0)+(hi-lo)*.05],'c-',lw=3)
            z.set_xticks(range(-20,35,5));z.tick_params(labelsize=8)
            if j==0:z.set_yticks([]);z.set_title(f'moment {lab}',fontsize=11)
            else:
                g=np.arange(np.ceil(lo+sh),hi+sh);z.set_yticks(g);z.grid(alpha=.28,lw=.5);z.set_ylim(lo+sh,hi+sh)
    fig.savefig(out,dpi=78);plt.close(fig)
