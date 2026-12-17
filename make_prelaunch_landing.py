#!/usr/bin/env python3
"""Временная страница /books/<slug>/ для QR отзыва, пока у книги нет ASIN (иначе QR ведёт в 404). noindex.
Кнопка ищет книгу на местном Amazon. После выхода заменить полной страницей (make_live_page.py).
  python3 make_prelaunch_landing.py niva "Lada Niva" /Users/jexxx/kdp/paperback/niva/niva-ebook-cover.jpg"""
import sys, urllib.parse
from pathlib import Path
from PIL import Image
import make_premium_pages as m, make_review_landings as r
slug, title, cover = sys.argv[1:4]
out = m.DEPLOY / 'books' / slug; out.mkdir(parents=True, exist_ok=True)
assert not (out / 'index.html').exists() or 'prelaunch' in (out / 'index.html').read_text(), 'там уже полная страница'
im = Image.open(cover).convert('RGB'); im.thumbnail((640, 1024)); im.save(out / 'cover.jpg', quality=86)
q = urllib.parse.quote_plus(f'{title} Trivia Jan Walker')
js = r.JS.replace("'/dp/'+ASIN+'#customerReviews'", "'/s?k='+ASIN").replace('%s', q); assert '/s?k=' in js
head = m.HEAD.format(title=f'{title} Trivia & Fun Facts: leave a review — Jan Walker', css=m.CSS, path=f'/books/{slug}/', ogt='website',
                     desc='Read it? One honest sentence helps the next reader find this book.', img=f'/books/{slug}/cover.jpg',
                     extra='<meta name="robots" content="noindex">\n<!-- prelaunch -->\n')
body = f'''<body>{m.NAV}
<main class="wrap" id="review" style="text-align:center;padding:48px 0 70px">
<img src="/books/{slug}/cover.jpg" alt="{title} Trivia &amp; Fun Facts" width="260" style="border-radius:4px;box-shadow:0 18px 50px rgba(0,0,0,.5)">
<div class="kick" style="margin-top:28px">Already read it?</div>
<h1 style="font-size:clamp(28px,5vw,44px)">Tell the next reader</h1>
<p class="lede" style="max-width:52ch;margin:14px auto 26px">One honest sentence about the part you enjoyed helps this book more than any amount of advertising. Found an error? That matters even more: corrections reach the next edition.</p>
<p><a id="rv" class="btn" href="https://www.amazon.com/s?k={q}" rel="noopener">Leave a review on amazon.com</a></p>
</main>
{m.FOOT}{js}</body></html>'''
(out / 'index.html').write_text('<!doctype html>\n<html lang="en">\n' + head + body); print('ok', out)
