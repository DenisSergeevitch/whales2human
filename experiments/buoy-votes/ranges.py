"""Bounded HTTP read-only HDF5 view. Download metadata pages before scoring."""
from pathlib import Path
import os
import re
import subprocess
import tempfile

# HDF5 file-like access follows the range approach of T-2110.
# Each metadata page is cached locally outside the repository.

URL = 'https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/'
PAGE = 65536

class Remote:
    def __init__(self, name, cache):
        if not re.fullmatch(r'20[0-9-]+\.hdf5',name):
            raise ValueError(name)
        self.home=Path(cache)/name
        self.home.mkdir(parents=True,exist_ok=True)
        self.url=URL+name
        self.pos=0
        self.size=None
        self.pages={}
        self.data=[]
        self.bytes=0
        self.page(0)

    def fetch(self,offset,n):
        if offset<0 or n<=0 or n>64*1024*1024:
            raise ValueError((offset,n))
        end=offset+n-1
        with tempfile.TemporaryDirectory(dir=self.home) as folder:
            headers=Path(folder)/'meta'
            target=Path(folder)/'content'
            subprocess.run(['curl','-q','--proto','=https','--silent','--show-error','--fail',
                            '--max-time','165','--retry','3','--retry-delay','2',
                            '--header','Accept-Encoding: identity','--range',f'{offset}-{end}',
                            '--max-filesize',str(n),'--dump-header',str(headers),
                            '--output',str(target),self.url],check=True)
            ct=headers.read_text(encoding='latin1').lower()
            matches=re.findall(r'content-range: bytes (\d+)-(\d+)/(\d+)',ct)
            if not matches or not re.search('http/[^ ]+ 206',ct):
                raise ValueError('No byte range')
            a,b,size=map(int,matches[-1])
            if (a,b)!=(offset,end) or target.stat().st_size!=n or self.size not in (None,size):
                raise ValueError(('Wrong range',offset,end,a,b,size))
            self.size=size
            self.bytes+=n
            return target.read_bytes()

    def page(self, k):
        if k not in self.pages:
            file=self.home/f'p{k}.dat'
            size=self.home/'bytes.txt'
            if size.is_file(): self.size=int(size.read_text())
            n=PAGE if self.size is None else min(PAGE,self.size-k*PAGE)
            if not file.is_file():
                raw=self.fetch(k*PAGE,n)
                tmp=file.with_suffix('.part')
                tmp.write_bytes(raw)
                size.write_text(str(self.size))
                os.replace(tmp,file)
            block=file.read_bytes()
            if len(block)!=n: raise ValueError(file)
            self.pages[k]=block
        return self.pages[k]

    def tell(self):return self.pos
    def seek(self,offset,whence=0):
        self.pos=int((0,self.pos,self.size)[whence]+offset)
        return self.pos
    def readinto(self,b):
        first=self.pos
        stop=min(first+len(b),self.size)
        if first>=stop:return 0
        for i,chunk in self.data:
            if i<=first and stop<=i+len(chunk):
                b[:stop-first]=chunk[first-i:stop-i]
                self.pos=stop
                return stop-first
        if stop-first>4*PAGE or len(self.pages)>1850:
            raise OSError('Too many index pages or an unplanned block read.')
        while self.pos<stop:
            k,left=divmod(self.pos,PAGE)
            n=min(PAGE-left,stop-self.pos)
            b[self.pos-first:self.pos-first+n]=self.page(k)[left:left+n]
            self.pos+=n
        return self.pos-first

    def read(self, n):
        if not 0<=n<=67108864: raise ValueError(n)
        buf=bytearray(n)
        count=self.readinto(buf)
        return bytes(buf[:count])
