#!/usr/bin/env python3
"""Wie make_prelaunch_landing.py, nur deutsch: /de/books/<slug>/ für den Bewertungs-QR, solange es keine ASIN gibt. noindex.
  python3 make_prelaunch_landing_de.py boxster_de "Porsche Boxster" <cover.jpg>"""
import sys, urllib.parse
from pathlib import Path
from PIL import Image
import make_premium_pages as m, make_review_landings as r
slug, title, cover = sys.argv[1:4]
out = m.DEPLOY / 'de' / 'books' / slug; out.mkdir(parents=True, exist_ok=True)
assert not (out / 'index.html').exists() or 'prelaunch' in (out / 'index.html').read_text(), 'dort liegt schon die volle Seite'
im = Image.open(cover).convert('RGB'); im.thumbnail((640, 1024)); im.save(out / 'cover.jpg', quality=86)
q = urllib.parse.quote_plus(f'{title} Trivia Fakten Jan Walker')
js = r.JS.replace("'/dp/'+ASIN+'#customerReviews'", "'/s?k='+ASIN").replace('%s', q); assert '/s?k=' in js
head = m.HEAD.format(title=f'{title} Trivia & Fakten: Bewertung schreiben, Jan Walker', css=m.CSS, path=f'/de/books/{slug}/', ogt='website',
                     desc='Gelesen? Ein ehrlicher Satz hilft dem nächsten Leser, dieses Buch zu finden.', img=f'/de/books/{slug}/cover.jpg',
                     extra='<meta name="robots" content="noindex">\n<!-- prelaunch -->\n')
body = f'''<body>{m.NAV}
<main class="wrap" id="review" style="text-align:center;padding:48px 0 70px">
<img src="/de/books/{slug}/cover.jpg" alt="{title} Trivia &amp; Fakten" width="260" style="border-radius:4px;box-shadow:0 18px 50px rgba(0,0,0,.5)">
<div class="kick" style="margin-top:28px">Schon gelesen?</div>
<h1 style="font-size:clamp(28px,5vw,44px)">Sagen Sie es dem nächsten Leser</h1>
<p class="lede" style="max-width:52ch;margin:14px auto 26px">Ein ehrlicher Satz darüber, was Ihnen gefallen hat, hilft diesem Buch mehr als jede Werbung. Einen Fehler gefunden? Das ist noch wichtiger.</p>
<p><a id="rv" class="btn" href="https://www.amazon.de/s?k={q}" rel="noopener">Bewertung auf amazon.de schreiben</a></p>
</main>
{m.FOOT}{js}</body></html>'''
(out / 'index.html').write_text('<!doctype html>\n<html lang="de">\n' + head + body); print('ok', out)
