"""is the direction of the noise right, and does it turn the right way? A distant ship (noise from one direction that moves by 1 degree a minute) in independent noise, with a random array and upright"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,read,turning,track,world,chain
rng=np.random.default_rng(5); FS=8000
for snr in (3.,1.,.5):
    D=[]
    for _ in range(3):
        a0,k=rng.uniform(-180,180),rng.choice([-1.,1.]); N=FS*300; s=np.fft.rfft(rng.normal(size=N)); f=np.fft.rfftfreq(N,1/FS); up=np.array([1.,*rng.normal(0,.05,2)]); up/=np.linalg.norm(up); M=track.frame(up); hyd=.5*np.vstack([np.eye(3)[0],np.eye(3)[1],np.zeros(3),np.eye(3)[2]]); X=np.zeros((N,4))
        for w in range(10):
            z=np.radians(a0+k*(w*30+15)/60); U=np.array([np.cos(z),np.sin(z),.05])@M; i=slice(w*30*FS,(w+1)*30*FS)
            for c in range(4): X[i,c]=np.fft.irfft(s*np.exp(-2j*np.pi*f*(-hyd[c]@U/1500.)),N)[i]
        X=X*snr+rng.normal(size=X.shape); o=turning.flow(read.noise(X.astype('f4'),FS),track.S0,up,150,400); c=chain.drift(np.arange(10)*30+15.,o[:,0]); D.append((float(chain.turn(o[0,0]-a0-k*.25)),k,round(c[0],2),round(c[1],2),round(float(np.median(o[:,2])),2)))
    print('strength',snr,'(bearing error, true drift, found, its error, strength found)',D)
