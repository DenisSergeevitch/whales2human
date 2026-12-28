"""Version-pinned independent type contracts and fresh kernel replay."""
from collections import Counter
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent
CONTRACTS={
    "Choice": ("mix_mono both split_price odds terminal price carry square fraction "
               "coordinates interpolate chordCap envelope rounded").split(),
    "Visibility": "recorded eraseFlag commonChannel hiddenMix vertices overlap identicalRate".split(),
    "Witness": "realized balanced gridCheck".split(),
}
EXPECTED=[f"{module}.{key}" for module in CONTRACTS for key in CONTRACTS[module]]


def validate(log):
    lines=[]
    for f in EXPECTED:
        info="depends on axioms: [propext, Classical.choice, Quot.sound]"
        if f.startswith("Witness."):
            info="does not depend on any axioms"
        lines.append(f"'{f}' "+info)
    if log.strip().splitlines()!=lines:
        raise ValueError("Unexpected named axioms, missing statement or extra output")


def build(sdk, fresh, altered=None):
    sdk=Path(sdk).resolve()
    with TemporaryDirectory() as temp:
        target=Path(temp)
        def run(binary,*args):
            env={"LEAN_PATH":temp,"HOME":temp,"PATH":str(sdk)+os.pathsep+os.defpath,
                 "LEAN_NUM_THREADS":"1"}
            job=subprocess.run([str(sdk/binary),*args],cwd=temp,env=env,
                               stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=360)
            if job.returncode or "PANIC" in job.stdout or "sorryAx" in job.stdout:
                raise ValueError(f"Elaboration or kernel failure in {args}\n{job.stdout[:1000]}")
            return job.stdout
        version=run("lean","--version").strip()
        assert version.startswith("Lean (version 4.33.1,") and "819816b2e0a3" in version
        modules=[*CONTRACTS,"CheckChoice"]
        for name in modules:
            src=(ROOT/(name+".lean")).read_text()
            if altered and name==altered[0]:
                assert altered[1] in src
                src=src.replace(altered[1],altered[2],1)
            assert not re.search(r"\b(sorry|admit|axiom|native_decide|unsafe|implemented_by)\b",src)
            if name=="CheckChoice":
                assert re.findall(r"^example .*?:=\s*((?:Choice|Visibility|Witness)\.\w+)\s*$",
                                  src,re.M|re.S)==EXPECTED
            else:
                assert re.findall(r"^theorem (\w+)",src,re.M)==CONTRACTS[name]
            (target/(name+".lean")).write_text(src)
            log=run("lean","-j1","-o",name+".olean",name+".lean")
            if name=="CheckChoice":
                validate(log)
            else:
                assert not log.strip(), log[:500]
        kernel=run("leanchecker","-v",*modules)
        assert Counter(kernel.splitlines())==Counter("replaying "+m for m in modules)
        if fresh:
            assert run("leanchecker","-v","--fresh","CheckChoice").strip()=="replaying CheckChoice with --fresh"
        return dict(lean=version,axioms=log.splitlines(),modules=modules,fresh=fresh)
