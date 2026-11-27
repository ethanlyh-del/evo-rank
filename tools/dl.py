import json, os, time, requests, re
W=json.load(open('wiki.json',encoding='utf-8'))
S=requests.Session(); S.headers.update({"User-Agent":"EvoRankGame/1.0 (educational hobby project)"})
def slug(k): return re.sub(r'[^a-z0-9]+','-',k.lower()).strip('-')
for k,v in W.items():
    fn=f'../raw/{slug(k)}.jpg'
    if os.path.exists(fn) and not v.get('redl'): continue
    for i in range(6):
        r=S.get(v['thumb'],timeout=60)
        if r.status_code==200: break
        time.sleep(5*(i+1))
    r.raise_for_status()
    open(fn,'wb').write(r.content); time.sleep(0.5)
print('ok')
