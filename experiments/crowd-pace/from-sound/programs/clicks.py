"""clicks.py SOUND_FOLDER OUT_FOLDER PART PARTS : tables of clicks of whole recordings"""
import glob,os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import chain
F,O,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(O,exist_ok=True); t=time.time(); n=0
for p in sorted(glob.glob(F+'/*.flac'))[a::b]:
    o=f'{O}/{os.path.basename(p)[:-5]}.npz'
    if not os.path.exists(o): chain.save(o,*chain.clicks(chain.sound(p))); n+=1
print(n,'recordings',round(time.time()-t,1),'s')
