#!/usr/bin/env python3
"""Новые обложки (волна 14.12.2026) на сайт: covers/<slug>.jpg и все вшитые base64-обложки в *.html.

    python3 replace_covers.py          показать, что поменяется
    python3 replace_covers.py go       заменить

Источник: ~/kdp/paperback/<книга>/final/*-ebook-cover.jpg. Вшитую картинку узнаём по похожести на старую covers/<slug>.jpg
(dhash), подменяем новой того же размера. Книги без final/ (семейные, праздничные) не трогаем.
"""
import base64, glob, io, re, sys
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
MAP = {'civic': 'civic-type-r', 'japanese-car': 'jdm', '300zx': 'z32', 'pajerosport': 'pajerosport-classic'}
GO = 'go' in sys.argv

def dh(im):
    a = np.asarray(im.convert('L').resize((9, 16)), float); return (a[:, 1:] > a[:, :-1]).flatten()

old, new = {}, {}
for f in sorted(D.glob('covers/*.jpg')):
    k = f.stem; p = MAP.get(k, k.replace('_', '-'))
    e = glob.glob(f'/Users/jexxx/kdp/paperback/{p}/final/*-ebook-cover.jpg')
    if not e: continue
    old[k] = dh(Image.open(f)); new[k] = Image.open(e[0]).convert('RGB')

def jpg(im, size, q=85):
    b = io.BytesIO(); im.resize(size, Image.LANCZOS).save(b, 'JPEG', quality=q, optimize=True); return b.getvalue()

rx = re.compile(r'data:image/jpeg;base64,([A-Za-z0-9+/=]+)')
total = 0
for h in sorted(D.glob('**/*.html')):
    if '.git' in h.parts: continue
    s = h.read_text(); n = 0
    def sub(m):
        global n
        im = Image.open(io.BytesIO(base64.b64decode(m.group(1))))
        d = dh(im); k = min(old, key=lambda k: (old[k] != d).sum())
        if (old[k] != d).sum() > 12: return m.group(0)
        n += 1
        return 'data:image/jpeg;base64,' + base64.b64encode(jpg(new[k], im.size)).decode()
    s2 = rx.sub(sub, s)
    if n:
        total += n; print(f'{h.relative_to(D)}: {n}')
        if GO: h.write_text(s2)
for k, im in new.items():
    f = D / f'covers/{k}.jpg'
    if GO: f.write_bytes(jpg(im, Image.open(f).size, 90))
print(f'вшитых обложек: {total}, файлов covers/: {len(new)}', '(заменено)' if GO else '(проверка, без записи)')
