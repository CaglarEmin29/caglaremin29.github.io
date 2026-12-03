"""Builds the PixFull legal site (GitHub Pages) from the game's Legal texts.

Usage: python build.py <unity Legal folder> <output folder>
Example output folder: D:/caglaremin29.github.io/pixfull
"""
import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEGAL = Path(sys.argv[1])
OUT = Path(sys.argv[2])
SRC = ROOT / "src"

LANG_NAMES = {
    "en": "English", "tr": "Türkçe", "de": "Deutsch", "fr": "Français",
    "es": "Español", "it": "Italiano", "nl": "Nederlands", "pl": "Polski",
    "pt-PT": "Português", "ro": "Română", "cs": "Čeština",
}

CSS = """
:root{color-scheme:light dark;--fg:#1d1d1f;--muted:#666;--bg:#fafafa;--card:#fff;--line:#e3e3e3;--accent:#6b4ce6}
@media (prefers-color-scheme:dark){:root{--fg:#ececec;--muted:#a0a0a0;--bg:#141414;--card:#1e1e1e;--line:#333;--accent:#a593ff}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:760px;margin:0 auto;padding:32px 20px 64px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:28px 28px 20px}
h1{font-size:1.7rem;line-height:1.25;margin:0 0 8px}
h2{font-size:1.15rem;margin:28px 0 6px}
p{margin:0 0 14px}
a{color:var(--accent)}
nav.top{font-size:.9rem;margin-bottom:16px;color:var(--muted)}
nav.langs{font-size:.85rem;color:var(--muted);margin:0 0 18px}
nav.langs a{margin-right:10px}
ul.links{padding-left:20px}
footer{margin-top:24px;font-size:.8rem;color:var(--muted);text-align:center}
"""


def inline(text):
    out, pos = [], 0
    for m in re.finditer(r"\[([^\]]+)\]\(([^)\s]+)\)", text):
        out.append(html.escape(text[pos:m.start()]))
        out.append(f'<a href="{html.escape(m.group(2))}">{html.escape(m.group(1))}</a>')
        pos = m.end()
    out.append(html.escape(text[pos:]))
    return "".join(out)


def md_to_html(md):
    title, parts = "PixFull", []
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = [l.strip() for l in block.strip().splitlines() if l.strip()]
        for i, line in enumerate(lines):
            if line.startswith("## "):
                parts.append(f"<h2>{inline(line[3:])}</h2>")
            elif line.startswith("# "):
                title = line[2:]
                parts.append(f"<h1>{inline(title)}</h1>")
            else:
                parts.append(f"<p>{inline(' '.join(lines[i:]))}</p>")
                break
    return title, "\n".join(parts)


def page(lang, title, body, langs_nav=""):
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<style>{CSS}</style>
</head>
<body>
<main>
<nav class="top"><a href="./">PixFull</a></nav>
{langs_nav}
<div class="card">
{body}
</div>
<footer>PixFull · Muhammed Emin Çağlar · <a href="mailto:ganzimidagames@gmail.com">ganzimidagames@gmail.com</a></footer>
</main>
</body>
</html>
"""


def build_doc(kind, sources):
    """sources: {lang: Path}. Writes kind-<lang>.html and kind.html (English)."""
    order = [l for l in LANG_NAMES if l in sources]
    for lang in order:
        nav = "<nav class=\"langs\">" + "".join(
            f'<a href="{kind}-{l}.html">{LANG_NAMES[l]}</a>' for l in order if l != lang
        ) + "</nav>" if len(order) > 1 else ""
        title, body = md_to_html(sources[lang].read_text(encoding="utf-8"))
        doc = page(lang, title, body, nav)
        (OUT / f"{kind}-{lang}.html").write_text(doc, encoding="utf-8")
        if lang == "en":
            (OUT / f"{kind}.html").write_text(doc, encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    for kind in ("privacy", "terms"):
        build_doc(kind, {p.stem[len(kind) + 1:]: p for p in LEGAL.glob(f"{kind}-*.txt")})

    build_doc("delete-account", {
        "en": SRC / "delete-account-en.txt",
        "tr": LEGAL / "delete-account-tr.txt",
    })

    index = """<h1>PixFull</h1>
<p>Color-by-number pixel art game by Muhammed Emin Çağlar.</p>
<ul class="links">
<li><a href="privacy.html">Privacy Policy</a> · <a href="privacy-tr.html">Gizlilik Politikası</a></li>
<li><a href="terms.html">Terms of Use</a> · <a href="terms-tr.html">Kullanım Şartları</a></li>
<li><a href="delete-account.html">Account and Data Deletion</a> · <a href="delete-account-tr.html">Hesap ve Veri Silme</a></li>
</ul>
<p>Contact: <a href="mailto:ganzimidagames@gmail.com">ganzimidagames@gmail.com</a></p>"""
    (OUT / "index.html").write_text(page("en", "PixFull", index), encoding="utf-8")
    print("\n".join(sorted(p.name for p in OUT.iterdir())))


if __name__ == "__main__":
    main()
