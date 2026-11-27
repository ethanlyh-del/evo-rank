# 用維基百科查每種動物：確認條目存在、取中文(臺灣)名、代表照片與授權
import json, time, requests, sys, os
import tree

UA = {"User-Agent": "EvoRankGame/1.0 (educational hobby project)"}
S = requests.Session(); S.headers.update(UA)
OUT = os.path.join(os.path.dirname(__file__), "wiki.json")

def leaves(n, acc):
    if "latin" in n: acc.append(n); return acc
    for k in n["kids"]: leaves(k, acc)
    return acc

def api(url, **p):
    p.update(format="json", formatversion=2)
    for i in range(8):
        r = S.get(url, params=p, timeout=30)
        if r.status_code == 200: return r.json()
        time.sleep(10 * (i + 1))
    r.raise_for_status()

EN = "https://en.wikipedia.org/w/api.php"
ZH = "https://zh.wikipedia.org/w/api.php"
CM = "https://commons.wikimedia.org/w/api.php"

def main():
    L = leaves(tree.TREE, [])
    res = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    todo = [l for l in L if l["latin"] not in res]
    for i in range(0, len(todo), 20):
        chunk = todo[i:i+20]
        d = api(EN, action="query", titles="|".join(c["latin"] for c in chunk), redirects=1,
                prop="pageimages|langlinks|pageprops", piprop="name|original", pilicense="free",
                lllang="zh", lllimit=500, ppprop="wikibase_item")
        norm = {x["from"]: x["to"] for x in d["query"].get("normalized", [])}
        redir = {x["from"]: x["to"] for x in d["query"].get("redirects", [])}
        pages = {p["title"]: p for p in d["query"]["pages"]}
        for c in chunk:
            t = norm.get(c["latin"], c["latin"]); t = redir.get(t, t)
            p = pages.get(t, {})
            res[c["latin"]] = {
                "enTitle": p.get("title"), "missing": p.get("missing", False),
                "image": p.get("pageimage"), "qid": p.get("pageprops", {}).get("wikibase_item"),
                "zhTitle": (p.get("langlinks") or [{}])[0].get("title"),
            }
        json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        time.sleep(4)
    # 臺灣用字標題
    need = [k for k, v in res.items() if v.get("zhTitle") and "zhTW" not in v]
    for i in range(0, len(need), 40):
        ch = need[i:i+40]
        d = api(ZH, action="query", titles="|".join(res[k]["zhTitle"] for k in ch), prop="info",
                inprop="varianttitles", redirects=1)
        q = d["query"]
        rd = {x["from"]: x["to"] for x in q.get("redirects", [])}
        nm = {x["from"]: x["to"] for x in q.get("normalized", [])}
        pages = {p["title"]: p for p in q["pages"]}
        for k in ch:
            t = res[k]["zhTitle"]; t = nm.get(t, t); t = rd.get(t, t)
            vt = pages.get(t, {}).get("varianttitles", {})
            res[k]["zhTW"] = vt.get("zh-tw") or vt.get("zh-hant") or t
        time.sleep(4)
    # 圖片授權與縮圖網址
    need = [k for k, v in res.items() if v.get("image") and "thumb" not in v]
    for i in range(0, len(need), 40):
        ch = need[i:i+40]
        d = api(CM, action="query", titles="|".join("File:" + res[k]["image"] for k in ch), prop="imageinfo",
                iiprop="url|extmetadata|size", iiurlwidth=480)
        q = d["query"]
        nm = {x["from"]: x["to"] for x in q.get("normalized", [])}
        pages = {p["title"]: p for p in q["pages"]}
        for k in ch:
            t = "File:" + res[k]["image"]; t = nm.get(t, t)
            ii = (pages.get(t, {}).get("imageinfo") or [{}])[0]
            md = ii.get("extmetadata", {})
            res[k]["thumb"] = ii.get("thumburl")
            res[k]["w"], res[k]["h"] = ii.get("width"), ii.get("height")
            res[k]["artist"] = md.get("Artist", {}).get("value", "")
            res[k]["license"] = md.get("LicenseShortName", {}).get("value", "")
        time.sleep(4)
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    miss = [k for k, v in res.items() if v["missing"] or not v.get("image")]
    print("total", len(res), "no page/image:", miss)

if __name__ == "__main__":
    main()
