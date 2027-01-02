"""Optional download of version-pinned public inputs to the private cache."""
import sys,hashlib,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tables import ROOT,files
def run(folder):
    folder.mkdir(exist_ok=True,parents=True)
    for line in (ROOT/'inputs.tsv').read_text().splitlines():
        key,name,expected,url=line.split('\t')
        path=folder/name
        if not path.exists():
            data=subprocess.check_output(['curl','-fsSL','--max-time','90','--max-filesize','5000000','--retry','2',url])
            if hashlib.sha256(data).hexdigest()!=expected:raise ValueError(key)
            with path.open('xb') as f:f.write(data)
    files(folder)
if __name__=='__main__':run(Path(sys.argv[1]))
