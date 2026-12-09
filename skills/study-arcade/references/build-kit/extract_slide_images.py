"""Pull pictures out of slide decks into simg/, resized for the page.

Usage: python extract_slide_images.py <slides-folder>
Each picture is saved as simg/c{chapter}_s{slide}_{shape}.jpg, at most 1200 px on the long edge,
JPEG quality 80 (PNG kept only when it has transparency), so the built page stays under the 16 MB artifact cap.
"""
import glob, io, os, re, sys
from pptx import Presentation
from PIL import Image

SRC = sys.argv[1] if len(sys.argv) > 1 else '.'
MAXPX = 1200
os.makedirs('simg', exist_ok=True)

def save(blob, base):
    try:
        im = Image.open(io.BytesIO(blob))
        im.thumbnail((MAXPX, MAXPX))
        if im.mode in ('RGBA', 'LA', 'P') and 'A' in im.convert('RGBA').getbands() and im.convert('RGBA').getextrema()[3][0] < 255:
            im.save(base + '.png', optimize=True)
        else:
            im.convert('RGB').save(base + '.jpg', 'JPEG', quality=80, optimize=True)
        return True
    except Exception as e:
        print('  skip', base, e)
        return False

for f in sorted(glob.glob(os.path.join(SRC, '*Chapter_*.pptx'))):
    ch = int(re.search(r'Chapter_0*(\d+)', f).group(1))
    n = 0
    for i, s in enumerate(Presentation(f).slides, 1):
        def walk(shs):
            global n
            for sh in shs:
                if sh.shape_type == 6:
                    walk(sh.shapes)
                elif hasattr(sh, 'image'):
                    try:
                        blob = sh.image.blob
                    except Exception:
                        continue
                    if len(blob) < 8000: continue  # icons and bullets
                    if save(blob, f'simg/c{ch}_s{i}_{sh.shape_id}'): n += 1
        walk(s.shapes)
    print(ch, n)
