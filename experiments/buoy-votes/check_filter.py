"""Extra input validation. Check one compressed second per channel by direct summation."""
from argparse import ArgumentParser
from pathlib import Path
import struct
import sys
import zlib

import h5py
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from read_sections import Remote, manifest, SIDES, SET, HERTZ


def unshuffle(raw):
    # The ETH HDF5 filters here are byte shuffle, zlib, Fletcher32.
    data = raw[:-4]
    words = np.frombuffer(data + bytes(len(data)%2),dtype='<u2').astype(np.uint64)
    s = [int(words.sum()),int(words.cumsum().sum())]
    sums = tuple(1+(v-1)%65535 if v else 0 for v in s)
    if sums!=struct.unpack('>HH',raw[-4:]):
        raise ValueError('Fletcher32 mismatch')
    d = zlib.decompressobj()
    payload = d.decompress(data,4*HERTZ+1)
    if not d.eof or d.unused_data or len(payload)!=4*HERTZ:
        raise ValueError('Wrong chunk size')
    return np.frombuffer(payload,dtype=np.uint8).reshape(4,HERTZ).T.copy().view('<f4').ravel()


def taps():
    k = np.arange(-250,251)
    f = np.sinc(k/25)*np.kaiser(len(k),5.)
    return 4*f/f.sum()


def direct(data):
    # Central second with margins wider than filter support.
    output=np.arange(32,15968,37)
    centre=25*output
    j=centre[:,None]//4 + np.arange(-64,65)
    h=250+centre[:,None]-4*j
    weights=np.where((h>=0)&(h<=500),taps()[h.clip(0,500)],0.)
    return output,np.asarray((data[j]*weights).sum(axis=1)/512,dtype='<f4')


def validate(row,channels,output,cache):
    name=row['file']
    home=output/name[:10]
    first=int(row['offset'])
    second=first+120
    reader=Remote(name,cache)
    n=0
    worst=0.
    with h5py.File(reader,'r') as f:
        for b in SET:
            for c in channels:
                q=f['recorders/Rec-'+b+'/channels/Tetra-'+c]
                info=q.id.get_chunk_info_by_coord((second*HERTZ,))
                raw=reader.fetch(info.byte_offset,info.size)
                samples=unshuffle(raw)
                i,y=direct(samples)
                measured=np.load(home/f'{b}-{c}.npy',allow_pickle=False)[120*16000+i]
                # Floating point summation order can change the final bit.
                worst=max(worst,float(np.max(np.abs(y.astype(float)-measured))))
                np.testing.assert_allclose(y,measured,rtol=2e-6,atol=1e-12)
                n+=len(i)
    return n,worst


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('part',choices=['sides','top'])
    p.add_argument('arrays',type=Path)
    p.add_argument('cache',type=Path)
    p.add_argument('--only',nargs='*')
    args=p.parse_args()
    if args.part=='top' and not (HERE/'predictions.lock').exists():
        p.error('Lock the estimates first')
    for r in manifest():
        if args.only and r['file'][:10] not in args.only:
            continue
        total,err=validate(r,SIDES if args.part=='sides' else ('Top',),args.arrays,args.cache)
        print(r['file'][:10],total,'values, max absolute difference',f'{err:.3g}',flush=True)
