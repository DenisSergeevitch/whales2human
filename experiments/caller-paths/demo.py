"""Write an invented, labelled two-tag example to a fresh directory."""
from cases import CONFIG,draw,TYPES
import argparse
import json
from pathlib import Path
import soundfile as sf
from attribute import audio

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kind',choices=TYPES)
    p.add_argument('dest',type=Path)
    opt=p.parse_args()
    opt.dest.mkdir()
    a,b,marks=draw(opt.kind,0)
    config=dict(CONFIG,marks=marks,wearers_verified=False,direct_paths_verified=False,
                other_sources_excluded=False,calibration_verified=False)
    paths=[opt.dest/'A.wav',opt.dest/'B.wav']
    for f,x in zip(paths,[a,b]):
        sf.write(f,x,60000,subtype='PCM_16')
    (opt.dest/'config.json').write_text(json.dumps(config,indent=2)+'\n')
    print(json.dumps(audio(paths,config),indent=2))
