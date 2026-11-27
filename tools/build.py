import json, re, os, html
from PIL import Image
import tree
W=json.load(open('wiki.json',encoding='utf-8'))
def slug(k): return re.sub(r'[^a-z0-9]+','-',k.lower()).strip('-')
os.makedirs('../img',exist_ok=True)
A=[]
def strip(s): return html.unescape(re.sub(r'<[^>]+>','',s or '')).strip()[:80]
def walk(n):
    if 'latin' in n:
        k=n['latin']; s=slug(k); w=W[k]
        src=f'../raw/{s}.jpg'; dst=f'../img/{s}.jpg'
        im=Image.open(src).convert('RGB'); im.thumbnail((420,420)); im.save(dst,quality=82,optimize=True)
        A.append(dict(zh=n['zh'],en=n['en'],latin=k,tier=n['tier'],img=f'img/{s}.jpg',
            credit=strip(w.get('artist')),lic=w.get('license',''),file=w['image'],wiki=w['enTitle']))
        return len(A)-1
    return [n['label'],n['mya'],n['desc'],[walk(k) for k in n['kids']]]
T=walk(tree.TREE)
js='// 自動產生：tools/build.py\nconst ANIMALS='+json.dumps(A,ensure_ascii=False)+';\nconst TREE='+json.dumps(T,ensure_ascii=False)+';\n'
open('../data.js','w',encoding='utf-8').write(js)
print(len(A), os.path.getsize('../data.js'), sum(os.path.getsize('../img/'+f) for f in os.listdir('../img')))
