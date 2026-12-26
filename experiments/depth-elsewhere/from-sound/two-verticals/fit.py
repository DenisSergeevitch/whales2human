import json,sys,numpy as np,calib,upfit
S=np.array(json.load(open(sys.argv[1]))['wil532']['S']); L=calib.load('out','wil532'); Z=upfit.sets(L,S); H=460.; best=None
for g in ((1.,0,0),json.load(open(sys.argv[1]))['wil532']['up'],(np.cos(.26),0,np.sin(.26)),(np.cos(.26),0,-np.sin(.26))):
    up,k,h=upfit.run(Z,H,g); print('start',np.round(g,2),'->',None if up is None else 'lean %.1f toward %.0f'%(np.degrees(np.arccos(up[0])),np.degrees(np.arctan2(up[2],up[1]))),k,h[-1:],flush=True)
    if up is not None and (best is None or k>best[1]): best=(up,k,h)
up,k,h=best; json.dump(dict(S=S.tolist(),up=up.tolist(),tracks=k,hist=h),open('upfit-wil532.json','w'))
