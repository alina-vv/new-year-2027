from pathlib import Path
import re
from make_macro import generate
root = Path(__file__).resolve().parent
h = (root / "index.html").read_text(encoding="utf-8")
h = h.replace('<link rel="stylesheet" href="style.css">', '<style>\n' + (root / "style.css").read_text(encoding="utf-8") + '\n</style>')
macro_js = generate(root)
def inline(m):
    js = (macro_js if m.group(1) == "content/macro.js" else (root / m.group(1)).read_text(encoding="utf-8")).replace("</script", "<\\/script")
    return "<script>\n" + js + "\n</script>"
h = re.sub(r'<script src="([^"<>]+)"></script>', inline, h)
dist = root / "dist"
dist.mkdir(exist_ok=True)
for name in ["index.html", "auction_2027.html"]:
    (dist / name).write_text(h, encoding="utf-8")
print("Built dist/index.html and dist/auction_2027.html")
