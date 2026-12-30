"""Embed the approved proverb bank from a single uploaded archive."""
import base64, io, json, zipfile
from PIL import Image

EXPECTED = [["p0","Кот в мешке"],["p1","Делать из мухи слона"],["p2","Собака на сене"],["p3","Яблоко от яблони недалеко падает"],["p4","Вешать лапшу на уши"],["p5","Без труда не вытащишь и рыбку из пруда"],["p6","Лучше синица в руках, чем журавль в небе"],["p7","На воре шапка горит"],["p8","В тихом омуте черти водятся"],["p9","Сапожник без сапог"],["p10","Сидеть на двух стульях"],["p11","Пустить козла в огород"],["p12","Носить воду в решете"],["p13","Метать бисер перед свиньями"],["p14","Плясать под чужую дудку"],["p15","Делить шкуру неубитого медведя"],["p16","Палка о двух концах"],["p17","Кошки скребут на душе"],["p19","Не в свои сани не садись"],["p20","Жаба душит"]]

def generate(root):
    archive=root/"assets"/"proverbs_final_assets.zip"
    folder=root/"assets"/"proverbs"
    if archive.is_file():
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:raise ValueError("Corrupt proverbs archive")
            if len(z.namelist())!=21 or set(z.namelist())!={"manifest.json",*(key+".jpg" for key,_ in EXPECTED)}:
                raise ValueError("Unexpected proverbs archive contents")
            rows=json.loads(z.read("manifest.json"))
            images={k:z.read(k+".jpg") for k,_ in EXPECTED}
    elif (folder/"manifest.json").is_file():
        rows=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
        images={k:(folder/(k+".jpg")).read_bytes() for k,_ in EXPECTED}
    else:
        print("Proverbs: final assets not uploaded; keeping existing bank")
        return None
    if rows!=EXPECTED:raise ValueError("Unexpected proverb manifest")
    art={}
    for k,data in images.items():
        with Image.open(io.BytesIO(data)) as im:
            if im.format!="JPEG":raise ValueError("Not JPEG: "+k)
            im.load()
        art["proverb_"+k]="data:image/jpeg;base64,"+base64.b64encode(data).decode("ascii")
    bank=[["proverb_"+k,a] for k,a in rows]
    print("Proverbs: 20 puzzles, 20 JPEG illustrations")
    return "Object.assign(ART,"+json.dumps(art,ensure_ascii=False)+");\nVISUALS.proverbs="+json.dumps(bank,ensure_ascii=False)+";\n"
