"""Embed the reviewed 20 four-picture puzzles in the offline build."""
import base64, json, io
from PIL import Image

EXPLANATIONS = [
 "Пробоины на вернувшихся самолётах, победитель лотереи и успешный бизнесмен показывают видимую часть выборки; затонувшие или списанные суда напоминают о неудачных случаях.",
 "Демонстрационные признаки павлинов, оружие и защита, вредоносное ПО и антивирус, меч и доспехи иллюстрируют конкуренцию и ответное усиление.",
 "Дарвин, условная иллюстрация эволюции человека, различия клювов вьюрков и маскировка бабочек связаны с эволюцией и естественным отбором.",
 "Муравьи, музыканты, рабочие конвейера и хирурги выполняют разные функции ради общего результата.",
 "Горизонт событий, разрушенный мост, разбитое яйцо и край водопада символизируют необратимый рубеж.",
 "Горлышко часов, сужение дороги, одна касса и воронка ограничивают поток.",
 "Бумеранг и задний ход — обратное направление; антенна и звенья — связь.",
 "Открытая клетка и пустое кресло — свобода или свободное место; обвал графика и метеорит — падение.",
 "Зуб и медаль — золото; кабель и спил — сечение.",
 "Протез и ненатуральные цветы — искусственное; сито и кастинг — отбор.",
 "Велосипедный привод и якорь — цепь; аллергия и химический опыт — реакция.",
 "Засохшее растение и разряженная батарейка — мёртвые; метка на карте и знак конца предложения — точка.",
 "Молоко и снег — белый цвет; отбойный молоток и толпа — шум.",
 "Поплавок и пловец — плавающий; компас и обмен валют — курс.",
 "Зеркало и боковой путь — побочный; сценический дым и светофильтр — эффект.",
 "Близнецы и два желтка — двойные; гиря и ISO — стандарты.",
 "Земля и бельё — сухие; пицца и деление — остаток.",
 "Поддельная купюра и накладные усы — ложные; отпечатки пальца и лап — следы.",
 "Карта и договор — кредит; упражнение и передача ключей — доверие.",
 "Фигурист и раздвижная дверь — скользящие; функция и рабочие смены — график."
]

def generate(root):
    bank=json.loads((root/"tools/four/manifest.json").read_text(encoding="utf-8"))
    folder=root/"assets/four"
    sources=json.loads((folder/"sources.json").read_text(encoding="utf-8"))
    assert len(bank)==20 and len(EXPLANATIONS)==20
    assert sum(q["type"]=="А" for q in bank)==6
    art={}; rows=[]
    for i,q in enumerate(bank):
        assert len(q["items"])==4
        # Stable varied placement; the clue identifies the actual numbered pairs.
        perm=[[0,1,2,3],[1,0,3,2],[0,2,1,3],[3,0,2,1],[2,1,3,0],[1,3,0,2]][i%6]
        ids=[]; credits=[]
        for j in perm:
            item=q["items"][j]; k=item["id"]; s=sources[k]
            p=folder/(k+".jpg")
            with Image.open(p) as im:
                if im.format!="JPEG":raise ValueError("Not JPEG: "+k)
                im.load()
            name="four_"+k
            art[name]="data:image/jpeg;base64,"+base64.b64encode(p.read_bytes()).decode("ascii")
            ids.append(name)
            credits.append({"author":s.get("author",""),"license":s.get("license",""),"licenseUrl":s.get("license_url",""),"url":s.get("url",""),"title":s.get("title","")})
        hint=q["hint"]
        if q["type"]=="Б":
            first=" и ".join(str(k+1) for k,j in enumerate(perm) if j in (0,2))
            second=" и ".join(str(k+1) for k,j in enumerate(perm) if j in (1,3))
            hint=f"Картинки {first} — первое слово; {second} — второе."
        rows.append({"images":ids,"answer":q["answer"],"hint":hint,"explanation":EXPLANATIONS[i],"credits":credits})
    assert len(art)==80 and len(sources)==80
    print("Four: 20 puzzles, 80 JPEG images, 6 concepts and 14 phrases")
    return "Object.assign(ART,"+json.dumps(art,ensure_ascii=False)+");\nVISUALS.four="+json.dumps(rows,ensure_ascii=False)+";\n"
