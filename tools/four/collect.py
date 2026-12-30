"""Collect candidate images from Wikimedia Commons; no publishing or game changes."""
import argparse, html, io, json, re, time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parent
API="https://commons.wikimedia.org/w/api.php"
AGENT="NewYear2027PuzzleCollector/1.0 (https://github.com/alina-vv/new-year-2027)"
last=0
class RateLimited(Exception): pass

def get(url):
    global last
    for attempt in range(3):
        time.sleep(max(0,8-(time.monotonic()-last)))
        last=time.monotonic()
        try:
            with urlopen(Request(url,headers={"User-Agent":AGENT}),timeout=40) as f:
                data=f.read(25_000_001)
                if len(data)>25_000_000: raise ValueError("File exceeds 25 MB")
                return data
        except HTTPError as e:
            if e.code==429:
                retry=e.headers.get("Retry-After","")
                if attempt==0 and retry.isdigit() and int(retry)<=120:
                    time.sleep(max(30,int(retry))); continue
                raise RateLimited("HTTP 429; Retry-After="+retry)
            if e.code not in (500,502,503,504): raise
        except URLError:
            if attempt==2: raise
        time.sleep(20*(attempt+1))
    raise RuntimeError("Request failed after retries")

def plain(s):
    return html.unescape(re.sub(r"<[^>]+>","",s or "")).strip()

ARTICLE_HINTS = {
  "01_1": "Survivorship bias",
  "01_2": "Lottery",
  "01_3": "Business magnate",
  "01_4": "Ship graveyard",
  "02_1": "Peafowl",
  "02_2": "Anti-tank warfare",
  "02_3": "Antivirus software",
  "02_4": "Plate armour",
  "03_1": "Charles Darwin",
  "03_2": "Human evolution",
  "03_3": "Darwin's finches",
  "03_4": "Peppered moth evolution",
  "04_1": "Ant colony",
  "04_2": "Orchestra",
  "04_3": "Assembly line",
  "04_4": "Surgery",
  "05_1": "Black hole",
  "05_2": "Bridge fire",
  "05_3": "Egg as food",
  "05_4": "Waterfall",
  "06_1": "Hourglass",
  "06_2": "Lane (road)",
  "06_3": "Checkout (retail)",
  "06_4": "Funnel",
  "07_1": "Boomerang",
  "07_2": "Satellite dish",
  "07_3": "Reverse gear",
  "07_4": "Chain",
  "08_1": "Birdcage",
  "08_2": "Stock market crash",
  "08_3": "Movie theater",
  "08_4": "Meteor",
  "09_1": "Gold teeth",
  "09_2": "Coaxial cable",
  "09_3": "Gold medal",
  "09_4": "Dendrochronology",
  "10_1": "Prosthesis",
  "10_2": "Sieve",
  "10_3": "Artificial flower",
  "10_4": "Audition",
  "11_1": "Bicycle chain",
  "11_2": "Urticaria",
  "11_3": "Anchor",
  "11_4": "Chemical reaction",
  "12_1": "Plant wilting",
  "12_2": "Map symbol",
  "12_3": "Battery indicator",
  "12_4": "Full stop",
  "13_1": "Milk",
  "13_2": "Jackhammer",
  "13_3": "Snow",
  "13_4": "Crowd",
  "14_1": "Fishing float",
  "14_2": "Compass",
  "14_3": "Freestyle swimming",
  "14_4": "Exchange rate",
  "15_1": "Wing mirror",
  "15_2": "Fog machine",
  "15_3": "Siding (rail)",
  "15_4": "Photographic filter",
  "16_1": "Twin",
  "16_2": "Calibration",
  "16_3": "Double-yolked egg",
  "16_4": "International Organization for Standardization",
  "17_1": "Soil desiccation",
  "17_2": "Leftovers",
  "17_3": "Clothes line",
  "17_4": "Remainder",
  "18_1": "Counterfeit money",
  "18_2": "Fingerprint",
  "18_3": "False moustache",
  "18_4": "Animal track",
  "19_1": "Credit card",
  "19_2": "Trust fall",
  "19_3": "Loan",
  "19_4": "Key (lock)",
  "20_1": "Figure skating",
  "20_2": "Graph of a function",
  "20_3": "Sliding door",
  "20_4": "Shift work"
}
REJECTED = ["02_2","05_2","05_4","11_3","13_4","14_1","15_4","18_3","20_1"]
WIKI = "https://en.wikipedia.org/w/api.php"

def wiki_files(article):
    params={"action":"query","titles":article,"redirects":1,"prop":"pageimages|images",
            "piprop":"name","pilicense":"free","imlimit":30,"format":"json","formatversion":2}
    d=json.loads(get(WIKI+"?"+urlencode(params)))
    if "error" in d: raise ValueError(str(d["error"]))
    pages=d.get("query",{}).get("pages",[])
    if not pages:return []
    p=pages[0]
    lead=p.get("pageimage")
    # Prefer the article's own lead illustration. Do not choose random gallery photos.
    return ["File:"+lead] if lead else []

def file_candidates(titles):
    if not titles:return []
    return candidates("", titles=titles)

def candidates(query, titles=None):
    params={"action":"query","generator":"search","gsrsearch":query,
        "gsrnamespace":6,"gsrlimit":12,"prop":"imageinfo","iiprop":"url|size|mime|extmetadata",
        "iiurlwidth":960,"iiextmetadatafilter":"Artist|Credit|LicenseShortName|LicenseUrl|Attribution",
        "format":"json","formatversion":2,"maxlag":5}
    if titles:
        for key in ("generator","gsrsearch","gsrnamespace","gsrlimit"):params.pop(key,None)
        params["titles"]="|".join(titles)
    d=json.loads(get(API+"?"+urlencode(params)))
    if "error" in d:
        if d["error"].get("code")=="maxlag":raise RateLimited("API maxlag")
        raise ValueError(str(d["error"]))
    out=[]
    for p in sorted(d.get("query",{}).get("pages",[]),key=lambda x:x.get("index",999)):
        infos=p.get("imageinfo",[])
        if not infos:continue
        a=infos[0]; m=a.get("extmetadata",{})
        def val(k):return plain(m.get(k,{}).get("value",""))
        license=val("LicenseShortName")
        if not re.match(r"^(CC BY(?:-SA)? [1-4]\.\d|CC0|Public domain|PDM)",license,re.I):continue
        if a.get("mime") not in ("image/jpeg","image/png","image/svg+xml","image/webp"):continue
        if min(a.get("width",0),a.get("height",0))<320:continue
        if not a.get("thumburl"):continue
        if not val("Artist") and not re.match(r"^(CC0|Public domain|PDM)",license,re.I):continue
        out.append({"title":p["title"],"url":a["descriptionurl"],"thumbnail":a["thumburl"],
            "author":val("Artist"),"license":license,"license_url":val("LicenseUrl"),
            "credit":val("Credit"),"attribution":val("Attribution")})
    return out

def save_json(path,obj):
    tmp=path.with_suffix(".tmp");tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8");tmp.replace(path)

def preview(out,bank,records):
    e=html.escape
    sections=[]
    for q in bank:
        cells=[]
        for item in q["items"]:
            k=item["id"];r=records.get(k,{})
            img=f'<img src="images/{k}.jpg">' if (out/"images"/(k+".jpg")).exists() else '<div class="missing">Нет изображения</div>'
            search="https://commons.wikimedia.org/w/index.php?"+urlencode({"search":item["query"],"title":"Special:MediaSearch","type":"image"})
            credit=f'<a href="{e(r.get("url","#"),quote=True)}">{e(r.get("title",""))}</a> · {e(r.get("author",""))} · {e(r.get("license",""))}' if r.get("url") else e(r.get("error","Не обработано"))
            cells.append(f'<figure>{img}<figcaption><b>{k} · {e(item["label"])}</b><br>{credit}<br><a href="{e(search,quote=True)}">Другие варианты</a></figcaption></figure>')
        sections.append(f'<section><h2>{q["id"]}. {e(q["answer"])} · {q["type"]}</h2><div class="grid">{"".join(cells)}</div><p>{e(q["hint"])}</p></section>')
    (out/"preview.html").write_text('<!doctype html><html lang="ru"><meta charset="utf-8"><title>Проверка изображений</title><meta name="viewport" content="width=device-width, initial-scale=1"><style>body{background:#172c26;color:#f2e2bd;font:16px system-ui;margin:22px}section{border-top:1px solid #a48a57;padding:10px 0}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}figure{margin:0;background:#101e19;padding:8px}img,.missing{width:100%;height:230px;object-fit:contain;background:#0a1510}a{color:#e3c68a}figcaption{overflow-wrap:anywhere;font-size:13px}.missing{display:grid;place-items:center;color:#eab6a9}</style><h1>Кандидаты для 20 загадок</h1><p>Автоматический подбор: изображения ещё не утверждены.</p>'+''.join(sections)+'</html>',encoding="utf-8")

def main():
    p=argparse.ArgumentParser();p.add_argument("--out",default=str(ROOT/"four_candidates"));p.add_argument("--only",nargs="*");args=p.parse_args()
    bank=json.loads((ROOT/"manifest.json").read_text(encoding="utf-8"))
    assert len(bank)==20 and sum(len(x["items"]) for x in bank)==80
    out=Path(args.out);(out/"images").mkdir(parents=True,exist_ok=True)
    state=out/"sources.json"
    records=json.loads(state.read_text(encoding="utf-8")) if state.exists() else {}
    # Reject only the first-run images reviewed as unsuitable.
    if not (out/"review_v2.done").exists():
        for k in REJECTED:
            (out/"images"/(k+".jpg")).unlink(missing_ok=True)
            records.pop(k,None)
        save_json(state,records)
        (out/"review_v2.done").touch()
    stop=False
    try:
        for q in bank:
            for item in q["items"]:
                k=item["id"]; dest=out/"images"/(k+".jpg")
                if args.only and k not in args.only and q["id"] not in args.only:continue
                if dest.exists() and records.get(k,{}).get("status")=="ok":continue
                print(k,item["label"],flush=True)
                try:
                    opts=[]
                    try:
                        opts=file_candidates(wiki_files(ARTICLE_HINTS[k]))
                    except RateLimited:raise
                    except Exception as err:print("Article lookup:",k,err,flush=True)
                    if not opts:
                        opts=candidates(item["query"])
                    used={r.get("title") for rid,r in records.items() if rid!=k and r.get("status")=="ok"}
                    opts=[r for r in opts if r["title"] not in used]
                    if not opts:raise ValueError("No suitable licensed candidate")
                    r=opts[0]
                    with Image.open(io.BytesIO(get(r["thumbnail"]))) as im:
                        im=ImageOps.exif_transpose(im).convert("RGB")
                        im.thumbnail((1100,1100),Image.Resampling.LANCZOS)
                        im.save(dest,"JPEG",quality=89,optimize=True)
                    records[k]={**item,**r,"status":"ok","alternatives":opts[1:5]}
                except RateLimited as err:
                    print("Stopped:",err,flush=True);stop=True;break
                except Exception as err:
                    print("Failed:",k,str(err),flush=True)
                    records[k]={**item,"status":"error","error":str(err)}
                finally:save_json(state,records)
            if stop:break
    except KeyboardInterrupt:print("Interrupted; progress retained",flush=True)
    finally:
        save_json(state,records);preview(out,bank,records)
        n=sum(r.get("status")=="ok" and (out/"images"/(k+".jpg")).exists() for k,r in records.items())
        (out/"report.txt").write_text(f"Candidates: {n}/80\nRate limited: {stop}\n",encoding="utf-8")
        print(f"Candidates: {n}/80",flush=True)

if __name__=="__main__":main()
