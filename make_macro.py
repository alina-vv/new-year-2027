"""Build offline macro photographs and a separate visual review sheet."""
from pathlib import Path
import base64, html, io, json, math
from PIL import Image, ImageOps, ImageFilter, ImageStat

# IDs follow the downloaded manifest; manual centers are fractions of the oriented image.
# Other centers are selected by local texture, not by image generation.
CONFIG = [
 ("01_zipper", None, .19, .46),
 ("02_kiwi_alt", None, .19, .48),
 ("03_toothbrush", (.44,.44), .16, .38),
 ("04_matches", None, .18, .49),
 ("05_pencil", None, .18, .48),
 ("06_orange", None, .16, .42),
 ("07_grater", None, .19, .48),
 ("08_velcro", (.48,.43), .17, .35),
 ("09_pen", None, .17, .45),
 ("10_sponge", (.49,.46), .17, .47),
 ("11_teabag", None, .17, .43),
 ("12_bulb", None, .19, .48),
 ("13_cards", None, .18, .45),
 ("14_cork", None, .19, .48),
 ("15_cd_alt", (.76,.32), .18, .49),
 ("16_salt", None, .21, .52),
 ("17_sd", None, .19, .48),
 ("18_toilet_paper", None, .17, .45),
 ("19_bike_tire", (.40,.43), .18, .47),
 ("20_metal_sponge", None, .19, .48),
]

def box_at(w,h,cx,cy,fraction):
    # A 4:3 rectangle; fraction is relative to the largest fitting 4:3 rectangle.
    cw=max(4,round(min(w,h*4/3)*fraction))
    ch=max(3,round(cw*3/4))
    x=max(0,min(w-cw,round(cx-cw/2)))
    y=max(0,min(h-ch,round(cy-ch/2)))
    return (x,y,x+cw,y+ch)

def center(im,tight,medium):
    thumb=im.copy()
    thumb.thumbnail((750,750),Image.Resampling.LANCZOS)
    w,h=thumb.size
    gray=thumb.convert("L")
    edges=gray.filter(ImageFilter.FIND_EDGES)
    best=(-1,None)
    for ix in range(2,9):
        for iy in range(2,9):
            x,y=w*ix/10,h*iy/10
            a=box_at(w,h,x,y,tight)
            b=box_at(w,h,x,y,medium)
            g=gray.crop(a); e=edges.crop(a)
            # Favor distributed texture over a solitary strong edge or empty background.
            edge=ImageStat.Stat(e).mean[0]
            spread=ImageStat.Stat(g).stddev[0]
            mededge=ImageStat.Stat(edges.crop(b)).mean[0]
            tiles=[]
            tw,th=e.size
            for j in range(3):
                for i in range(3):
                    tile=e.crop((i*tw//3,j*th//3,(i+1)*tw//3,(j+1)*th//3))
                    tiles.append(ImageStat.Stat(tile).mean[0])
            coverage=sum(v>3 for v in tiles)/9
            score=(edge*.60+mededge*.20+min(spread,40)*.20)*(.35+.65*coverage)
            score*=1-.32*math.hypot(ix/10-.5,iy/10-.5)
            if score>best[0]:best=(score,(ix/10,iy/10))
    return best[1]

def jpeg(im):
    im=im.copy()
    im.thumbnail((1400,1050),Image.Resampling.LANCZOS)
    out=io.BytesIO()
    im.save(out,"JPEG",quality=88,optimize=True)
    return "data:image/jpeg;base64,"+base64.b64encode(out.getvalue()).decode("ascii")

def generate(root):
    folder=root/"assets"/"macro_originals"
    source={r["id"]:r for r in json.loads((folder/"sources.json").read_text(encoding="utf-8"))}
    art={}; rows=[]; credits=[]; report=[]; sections=[]
    for i,(key,manual,tight,medium) in enumerate(CONFIG):
        r=source[key]; p=folder/r["file"]
        if r["status"]!="ok" or not p.is_file():raise ValueError("Missing original: "+key)
        with Image.open(p) as raw:
            if raw.format!="JPEG":raise ValueError("Not JPEG: "+key)
            raw.load()
            im=ImageOps.exif_transpose(raw).convert("RGB")
        w,h=im.size
        if min(w,h)<900:raise ValueError("Original too small: "+key)
        cx,cy=manual or center(im,tight,medium)
        b=box_at(w,h,cx*w,cy*h,medium)
        # Recenter within the medium crop so the tight rectangle is guaranteed nested.
        a=box_at(b[2]-b[0],b[3]-b[1],cx*w-b[0],cy*h-b[1],tight/medium)
        a=(a[0]+b[0],a[1]+b[1],a[2]+b[0],a[3]+b[1])
        assert b[0]<=a[0]<a[2]<=b[2] and b[1]<=a[1]<a[3]<=b[3]
        assert a!=b and b!=(0,0,w,h)
        answer=r["answer"].replace(" (запасной)","")
        ids=[f"macro{i:02d}{s}" for s in ("q","h","a")]
        for k,frame in zip(ids,(im.crop(a),im.crop(b),im)):
            art[k]=jpeg(frame)
        rows.append([*ids,answer])
        credit={"author":r["author"],"license":r["license"],"url":r["source_page"],"licenseUrl":r.get("license_url",""),"title":r["commons_title"]}
        credits.append(credit)
        report.append({"answer":answer,"file":p.name,"size":[w,h],"tight":a,"medium":b,"manual":manual is not None})
        esc=html.escape
        panels="".join(f'<figure><img src="{art[k]}"><figcaption>{label}</figcaption></figure>' for k,label in zip(ids,("100 — фрагмент","50 — подсказка","0 — оригинал")))
        sections.append(f'<section><h2>{i+1:02d}. {esc(answer)}</h2><div class="triplet">{panels}</div><p>{esc(p.name)} · {w} × {h} · <a href="{esc(credit["url"],quote=True)}">{esc(credit["author"])} / {esc(credit["license"])}</a></p></section>')
    assert len(rows)==20 and len(art)==60
    preview=root/"preview";preview.mkdir(exist_ok=True)
    (preview/"macro_preview.html").write_text('<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Макрозагадки — проверка</title><style>body{background:#172c26;color:#f2e2bd;font:16px system-ui;margin:24px}section{border-top:1px solid #a48a57;padding:12px 0}.triplet{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}figure{margin:0}img{width:100%;height:240px;object-fit:contain;background:#0d1c17}a{color:#e3c68a}figcaption{padding:5px}p{overflow-wrap:anywhere}@media(max-width:650px){img{height:130px}}</style><h1>20 макрозагадок — проверка кадрирования</h1>'+''.join(sections)+'</html>',encoding="utf-8")
    (preview/"macro_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Macro: 20 originals, 60 JPEG frames, nested crops verified")
    return "Object.assign(ART,"+json.dumps(art,ensure_ascii=False)+");\nVISUALS.macro="+json.dumps(rows,ensure_ascii=False)+";\nconst MACRO_CREDITS="+json.dumps(credits,ensure_ascii=False)+";\n"
