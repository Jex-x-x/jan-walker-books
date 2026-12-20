#!/usr/bin/env python3
"""Сторож: на каждую страницу книги ведёт QR из напечатанной книги, значит кнопка отзыва и подсчёт скана обязаны быть.
Запускается из .git/hooks/pre-commit, то есть выложить сайт без них нельзя. Чинить: python3 make_review_block.py"""
import re, sys
from pathlib import Path

root = Path(__file__).parent
bad = []
for f in [*root.glob('books/*/index.html'), *root.glob('de/books/*/index.html'), *root.glob('es/books/*/index.html')]:
    s = f.read_text()
    if 'http-equiv="refresh"' in s[:600]:
        continue
    on_sale = re.search(r'href="https://www\.amazon\.[a-z.]+/dp/\w+', s)   # «Coming soon» без ASIN не проверяем
    if on_sale and ('#customerReviews' not in s or not any(k in s.replace(' ', '') for k in ("path:'qr'", "'qrhc':'qr'")) ):   # метка ?r=hc (твёрдая) и ?r=1 считаются отдельными путями
        bad.append(str(f.relative_to(root).parent))
if bad:
    print('НЕТ кнопки отзыва или подсчёта QR:', ' '.join(sorted(bad)))
    sys.exit(1)
print('кнопки отзыва на месте')
