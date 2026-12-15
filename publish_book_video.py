#!/usr/bin/env python3
"""Ролик книги в стиле Etsy (стоит на столе → листаем → титр, 1080x1350) на страницу книги (Ян 15.12.2026).

    python3 publish_book_video.py <slug> [<slug> ...]

Источник: ~/kdp/tools/book-video/out/<slug>-book.mp4 (make_std_video.py). На сайт: video/<slug>-book-<размер>.mp4
и постер (кадр стоящей книги). Есть блок #trailer — меняем ролик и постер; нет — вставляем блок перед #aplus
(и стили #trailer, если их на странице нет). Старые *-promo-* файлы не удаляем.
"""
import re, shutil, subprocess, sys
from pathlib import Path

DEPLOY = Path(__file__).resolve().parent
VDIR = DEPLOY / 'video'
SRC = Path('/Users/jexxx/kdp/tools/book-video/out')
MAP = {'civic': 'civic-type-r', 'japanese-car': 'jdm', '300zx': 'z32', 'pajerosport': 'pajerosport-classic'}  # страница → ролик
CSS = """#trailer { padding: 56px 0; background: var(--paper-deep); }
#trailer video { display: block; width: min(560px, 92vw); margin: 0 auto; border-radius: 10px; box-shadow: 0 30px 60px -30px rgba(29,33,48,.45); background: #10131e; }
#trailer video.vertical { width: auto; height: min(720px, 78vh); max-width: 92vw; }
#trailer .sec-head { margin-bottom: 30px; }
"""

def block(v, p, sec):
    return f"""<section id="trailer">
  <div class="wrap">
    <div class="sec-head">
      <div class="kicker">Watch</div>
      <h2>Leaf through the book</h2>
      <div class="rule"></div>
    </div>
    <video class="vertical" controls playsinline preload="metadata" poster="/video/{p}">
      <source src="/video/{v}" type="video/mp4">
    </video>
  </div>
</section>

"""

for slug in sys.argv[1:]:
    src, page = SRC / f'{MAP.get(slug, slug)}-book.mp4', DEPLOY / f'books/{slug}/index.html'
    if not src.exists(): print(f'❌ {slug}: нет {src}'); continue
    if not page.exists(): print(f'❌ {slug}: нет страницы'); continue
    ver = src.stat().st_size
    v, p = f'{slug}-book-{ver}.mp4', f'{slug}-book-{ver}-poster.jpg'
    shutil.copy(src, VDIR / v)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '0.1', '-i', str(src), '-frames:v', '1', '-q:v', '3', str(VDIR / p)], check=True)
    s = page.read_text()
    if '<section id="trailer">' in s:
        s2 = re.sub(r'<section id="trailer">.*?</section>\n*', block(v, p, None), s, count=1, flags=re.S)
    else:
        if '<section id="aplus">' not in s: print(f'❌ {slug}: некуда вставить (нет #aplus)'); continue
        s2 = s.replace('<section id="aplus">', block(v, p, None) + '<section id="aplus">', 1)
    if '#trailer video' not in s2:
        s2 = s2.replace('</style>', CSS + '</style>', 1)
    page.write_text(s2)
    print(f'✅ {slug}: /video/{v}')
