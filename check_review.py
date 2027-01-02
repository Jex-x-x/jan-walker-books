#!/usr/bin/env python3
"""Сторож: на каждую страницу книги ведёт QR из напечатанной книги, значит кнопка отзыва и подсчёт скана обязаны быть.
Запускается из .git/hooks/pre-commit, то есть выложить сайт без них нельзя. Чинить: zsh ~/kdp/marketing/site/v3/site.sh"""
import re, sys
from pathlib import Path

root = Path(__file__).parent
JS = (root / 'a/site.js').read_text() if (root / 'a/site.js').exists() else ''
COUNTS = "'qrhc':'qr'" in JS and 'goatcounter.count' in JS   # новый сайт (02.01.2027): подсчёт скана в общем a/site.js
bad = []
for f in [*root.glob('books/*/index.html'), *root.glob('de/books/*/index.html'), *root.glob('es/books/*/index.html')]:
    s = f.read_text()
    if 'http-equiv="refresh"' in s[:600]:
        continue
    on_sale = re.search(r'href="https://www\.amazon\.[a-z.]+/dp/\w+', s)   # «Coming soon» без ASIN не проверяем
    if '/a/site.js' in s:   # новый вид: блок отзыва, кнопка с ASIN этой книги, общий скрипт с подсчётом
        if not COUNTS or 'id="review"' not in s or (on_sale and not re.search(r'data-r="\w{10}"', s)): bad.append(str(f.relative_to(root).parent))
        continue
    if on_sale and ('#customerReviews' not in s or not any(k in s.replace(' ', '') for k in ("path:'qr'", "'qrhc':'qr'")) ):   # метка ?r=hc (твёрдая) и ?r=1 считаются отдельными путями
        bad.append(str(f.relative_to(root).parent))
# твёрдые: QR ведёт на /premium/<папка книги>/?r=1#review (27.12.2026: p911 и z32 были 404, блока отзыва не было ни у одной)
import make_premium_pages as m
from unsell import DEAD
for b in m.BOOKS:
    f = root / 'premium' / b['slug'] / 'index.html'; a = root / 'premium' / b['pre'] / 'index.html'
    want = "path:'qr'" if b['asin'] in DEAD else f"ASIN=\"{b['asin']}\""     # снята с продажи (unsell.py): без кнопки Amazon, но блок и подсчёт QR обязаны быть
    if f.exists() and '/a/site.js' in (s := f.read_text()):
        if not COUNTS or 'id="review"' not in s or (b['asin'] not in DEAD and f'data-r="{b["asin"]}"' not in s) or not a.exists(): bad.append(f"premium/{b['pre']}")
        continue
    if not f.exists() or 'id="review"' not in f.read_text() or want not in f.read_text() or not a.exists(): bad.append(f"premium/{b['pre']}")
if bad:
    print('НЕТ кнопки отзыва или подсчёта QR:', ' '.join(sorted(bad)))
    sys.exit(1)
print('кнопки отзыва на месте')
