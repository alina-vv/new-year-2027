from pathlib import Path
import re
from make_macro import generate
from make_four import generate as generate_four
from make_proverbs import generate as generate_proverbs
root = Path(__file__).resolve().parent
h = (root / "index.html").read_text(encoding="utf-8")
h = h.replace('<link rel="stylesheet" href="style.css">', '<style>\n' + (root / "style.css").read_text(encoding="utf-8") + '\n</style>')
macro_js = generate(root)
four_js = generate_four(root)
proverbs_js = generate_proverbs(root)
def inline(m):
    js = (macro_js if m.group(1) == "content/macro.js" else four_js if m.group(1) == "content/four-pictures.js" else proverbs_js if m.group(1) == "content/proverbs.js" and proverbs_js is not None else (root / m.group(1)).read_text(encoding="utf-8")).replace("</script", "<\\/script")
    return "<script>\n" + js + "\n</script>"
h = re.sub(r'<script src="([^"<>]+)"></script>', inline, h)
dist = root / "dist"
dist.mkdir(exist_ok=True)
for name in ["index.html", "auction_2027.html"]:
    (dist / name).write_text(h, encoding="utf-8")
print("Built dist/index.html and dist/auction_2027.html")

phone = (root / "phone.html").read_text(encoding="utf-8")
phone = re.sub(r'<script src="([^"<>]+)"></script>', inline, phone)
(dist / "phone.html").write_text(phone, encoding="utf-8")
print("Built dist/phone.html (standalone secret phrases)")
