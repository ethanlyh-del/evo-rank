import json, re, sys
from PIL import Image, ImageDraw, ImageFont
import tree
from fetch import leaves
L=leaves(tree.TREE,[])
def slug(k): return re.sub(r'[^a-z0-9]+','-',k.lower()).strip('-')
font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18)
C=6; R=5; T=200
for s in range(0,len(L),C*R):
    im=Image.new('RGB',(C*T,R*(T+24)),'white'); d=ImageDraw.Draw(im)
    for j,l in enumerate(L[s:s+C*R]):
        p=Image.open(f'../raw/{slug(l["latin"])}.jpg').convert('RGB'); p.thumbnail((T,T))
        x=(j%C)*T; y=(j//C)*(T+24)
        im.paste(p,(x+(T-p.width)//2,y+(T-p.height)//2))
        d.text((x+3,y+T),f'{s+j} {l["zh"][:9]}',fill='black',font=font)
    im.save(f'../raw_sheet_{s//(C*R)}.jpg',quality=80)
print('done')
