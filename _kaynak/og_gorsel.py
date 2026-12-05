"""Blog yazılarının paylaşım görselleri (1200x630) — assets/img/blog/<slug>.jpg.
Kaynak: BLOG listesindeki 'gorsel' (assets/img/<gorsel>.webp). Pillow gerekir.
Kullanım: python3 _kaynak/og_gorsel.py
"""
import importlib.util
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build", ROOT / "_kaynak" / "build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

W, H = 1200, 630
hedef_klasor = ROOT / "assets" / "img" / "blog"
hedef_klasor.mkdir(parents=True, exist_ok=True)
for y in build.BLOG:
    im = Image.open(ROOT / "assets" / "img" / f"{y['gorsel']}.webp").convert("RGB")
    olcek = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * olcek), round(im.height * olcek)), Image.LANCZOS)
    sol = (im.width - W) // 2
    ust = int((im.height - H) * 0.4)  # dikey görsellerde biraz yukarıdan kırp
    im.crop((sol, ust, sol + W, ust + H)).save(hedef_klasor / f"{y['slug']}.jpg", quality=82, optimize=True, progressive=True)
    print("og:", y["slug"])
