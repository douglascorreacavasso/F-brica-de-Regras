"""Generate a Windows AMD64 COFF resource object from the project ICO (no external SDK)."""
import struct, sys
from pathlib import Path
P=lambda f,*x:struct.pack('<'+f,*x)
ico=Path(sys.argv[1]).read_bytes();reserved,kind,count=struct.unpack_from('<HHH',ico)
assert reserved==0 and kind==1 and count>0
images={};group=P('HHH',0,1,count)
for i in range(count):
    w,h,c,r,planes,bpp,size,off=struct.unpack_from('<BBBBHHII',ico,6+16*i)
    assert off+size<=len(ico)
    images[i+1]=ico[off:off+size];group+=P('BBBBHHIH',w,h,c,r,planes,bpp,size,i+1)
tree={3:{i:{0x409:data} for i,data in images.items()},14:{1:{0x409:group}}}
blob=bytearray();relocs=[]
def alloc(n):
    off=len(blob);blob.extend(b'\0'*n);return off
def put(off,data):blob[off:off+len(data)]=data
def align():
    if len(blob)%4:alloc(4-len(blob)%4)
def directory(node):
    off=alloc(16+8*len(node));put(off,P('IIHHHH',0,0,0,0,0,len(node)))
    for idx,(key,value) in enumerate(sorted(node.items())):
        if isinstance(value,dict):target=directory(value)|0x80000000
        else:
            target=alloc(16);align();dataoff=alloc(len(value));put(dataoff,value);put(target,P('IIII',dataoff,len(value),0,0));relocs.append(target);align()
        put(off+16+idx*8,P('II',key,target))
    return off
assert directory(tree)==0
# COFF section + a single section symbol. Each IMAGE_REL_AMD64_ADDR32NB relocation
# instructs Go's linker to fix the leaf data RVA against the final .rsrc section.
raw=60;rel=raw+len(blob);sym=rel+10*len(relocs)
header=P('HHIIIHH',0x8664,1,0,sym,1,0,0)
section=P('8sIIIIIIHHI',b'.rsrc\0\0\0',0,0,len(blob),raw,rel,0,len(relocs),0,0x40300040)
reldata=b''.join(P('IIH',r,0,3) for r in relocs)
symbol=P('8sIhHBB',b'.rsrc\0\0\0',0,1,0,3,0)
Path(sys.argv[2]).write_bytes(header+section+blob+reldata+symbol+P('I',4))
