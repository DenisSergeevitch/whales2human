"""watch_clicks.py SOUND_FOLDER OUT_FOLDER N PART PARTS : tables of clicks of recordings as they arrive, until N are done or the file DONE stands in the sound folder"""
import glob,os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import chain
F,O,N,a,b=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); os.makedirs(O,exist_ok=True); t=time.time(); n=0; c=0
while True:
    end=os.path.exists(F+'/DONE'); todo=[p for p in sorted(glob.glob(F+'/*.flac')) if sum(map(ord,os.path.basename(p)))%b==a and not os.path.exists(f'{O}/{os.path.basename(p)[:-5]}.npz')]
    for p in todo: s=time.time(); q=f'{O}/{os.path.basename(p)[:-5]}'; chain.save(q+f'.tmp.npz',*chain.clicks(chain.sound(p))); os.rename(q+'.tmp.npz',q+'.npz'); n+=1; c+=time.time()-s
    if end and not todo: break
    if not todo: time.sleep(.5)
print(n,'recordings',round(time.time()-t,1),'s, calculating',round(c,1),'s')
