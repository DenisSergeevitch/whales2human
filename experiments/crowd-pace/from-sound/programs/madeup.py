"""Made-up whales: a test of clicks, tracks, mixing and matching with everything known. Writes flac files, no recording used but the calibration of the development run."""
import pickle,sys,numpy as np,soundfile as sf
sys.path.insert(0,'.'); import chain; from chain import lander
cal=pickle.load(open('box/dev384.pkl','rb'))['cal']; rng=np.random.default_rng(5); FS=16000; n=FS*539; Ti=np.linalg.inv(cal['T']); up=cal['up']/np.linalg.norm(cal['up'])
e=np.cross(up,[1,0,0]); e/=np.linalg.norm(e); f=np.cross(up,e); fr=np.fft.rfftfreq(512,1/FS); S=np.exp(-((fr-3600)/900)**2)
def whale(x,az,iv,amp):
    v=Ti@(np.cos(np.radians(8))*(np.cos(az)*e+np.sin(az)*f)+np.sin(np.radians(8))*up); s=v/lander.C; t=1.0+rng.random(); d=lander.VERT@s; k=0
    while t<n/FS-1:
        i=int(t*FS); a=amp*10**(rng.normal()*2/20)
        for c in range(4): x[c,i-256:i+256]+=a*np.fft.irfft(S*np.exp(-2j*np.pi*fr*(256/FS+t-i/FS+d[c])),512)
        t+=iv*(1+.02*rng.normal()); k+=1
    return k
def rec(name,ws):
    x=1e-3*rng.normal(size=(4,n)); c=[whale(x,*w) for w in ws]; sf.write(f't3/snd/{name}.flac',(x.T).clip(-1,1),FS,subtype='PCM_24'); print(name,[(round(np.degrees(w[0])),w[1]) for w in ws],c)
A=.055*float(sys.argv[1]) if len(sys.argv)>1 else .055
rec('AMAR384.20190101T000618Z',[(0.3,.62,A)]); rec('AMAR384.20190101T004618Z',[(2.0,.55,A),(3.5,.48,A),(5.,.9,A)]); rec('AMAR384.20190101T010618Z',[]); rec('AMAR384.20190101T014618Z',[(0.33,.5,A)])
