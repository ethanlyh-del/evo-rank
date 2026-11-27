import sys, json, time, requests, io
from PIL import Image, ImageDraw, ImageFont
S=requests.Session(); S.headers.update({"User-Agent":"EvoRankGame/1.0 (educational hobby project)"})
font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',16)
def get(p):
    p.update(format='json',formatversion=2)
    for i in range(6):
        r=S.get('https://commons.wikimedia.org/w/api.php',params=p,timeout=30)
        if r.status_code==200: return r.json()
        time.sleep(8*(i+1))
out={}
for q in sys.argv[1:]:
    d=get(dict(action='query',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=12,prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=300))
    pages=sorted(d['query']['pages'],key=lambda p:p.get('index',0))
    im=Image.new('RGB',(4*300,3*240),'white'); dr=ImageDraw.Draw(im); lst=[]
    for j,p in enumerate(pages[:12]):
        ii=p['imageinfo'][0]; lst.append({'title':p['title'],'thumb':ii['thumburl'],'artist':ii['extmetadata'].get('Artist',{}).get('value',''),'license':ii['extmetadata'].get('LicenseShortName',{}).get('value','')})
        for k in range(5):
            r=S.get(ii['thumburl'],timeout=60)
            if r.status_code==200: break
            time.sleep(5)
        t=Image.open(io.BytesIO(r.content)).convert('RGB'); t.thumbnail((300,220))
        x=(j%4)*300;y=(j//4)*240; im.paste(t,(x,y)); dr.text((x+4,y+220),str(j),fill='red',font=font)
        time.sleep(0.4)
    fn='../cand_'+q.replace(' ','_')+'.jpg'; im.save(fn); out[q]=lst
    time.sleep(2)
old=json.load(open('cands.json',encoding='utf-8')) if __import__('os').path.exists('cands.json') else {}
old.update(out); json.dump(old,open('cands.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok')
