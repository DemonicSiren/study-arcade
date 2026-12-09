import glob,re,os
from pptx import Presentation
from pptx.util import Emu
import sys, os
SRC = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs('simg', exist_ok=True)
for f in sorted(glob.glob(os.path.join(SRC, '*Chapter_*.pptx'))):
    ch=int(re.search(r'Chapter_0*(\d+)',f).group(1))
    p=Presentation(f);n=0
    for i,s in enumerate(p.slides,1):
        k=0
        def walk(shs):
            global n
            nonlocal_k=[0]
            for sh in shs:
                if sh.shape_type==6: walk(sh.shapes)
                elif hasattr(sh,'image'):
                    try:
                        im=sh.image
                        if len(im.blob)<8000: continue
                        out=f'simg/c{ch}_s{i}_{sh.shape_id}.{im.ext}'
                        open(out,'wb').write(im.blob); n+=1
                    except Exception: pass
        walk(s.shapes)
    print(ch,n)
