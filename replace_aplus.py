#!/usr/bin/env python3
"""A+ на страницах книг (aplus/<slug>/1,4,5,6.jpg = модули 1,4,5,6) из последних модулей KDP (Ян 15.12.2026).
    python3 replace_aplus.py [go]
Источник ~/kdp/tools/aplus-batch/out/<папка>/{v3,v2,}/moduleN_*.png; размер файла на сайте сохраняется. hc-* не трогаем."""
import os, sys
from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parent; A = Path('/Users/jexxx/kdp/tools/aplus-batch/out')
MAP = {'civic': 'civic_type_r', 'pajerosport': 'pajerosport-classic', '300zx': 'z32'}
MOD = {1: 'module1_hero', 4: 'module4_series', 5: 'module5_gift', 6: 'module6_author'}
GO = 'go' in sys.argv; n = 0
for d in sorted(p for p in (D / 'aplus').iterdir() if p.is_dir()):
    src = A / MAP.get(d.name, d.name)
    for i, m in MOD.items():
        f = d / f'{i}.jpg'
        cand = [src / v / f'{m}.png' for v in ('v3', 'v2', '')]
        s = next((c for c in cand if c.exists()), None)
        if not f.exists() or not s: continue
        if s.stat().st_mtime < 1797202800: continue      # модуль старше 14.12.2026 — не обновлялся, оставляем
        n += 1
        if GO: Image.open(s).convert('RGB').resize(Image.open(f).size, Image.LANCZOS).save(f, 'JPEG', quality=86, optimize=True)
print(f'A+ файлов: {n}', '(заменено)' if GO else '(проверка)')
