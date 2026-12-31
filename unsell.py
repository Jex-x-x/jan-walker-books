#!/usr/bin/env python3
"""Снятые с продажи книги: убрать со страниц кнопки Amazon, страницы и QR оставить. Повторный прогон безопасен.
Прогонять после сборщиков (build.py, make_premium_pages.py, make_review_landings.py): они вернут кнопки. 31.12.2026: книги концерна VW."""
import re, pathlib
D = pathlib.Path(__file__).parent
DEAD = ('B0HP7WGFJC B0HP7VM4F9 B0HXY1C5RL B0HX12N5Z7 B0HX11XJ9W B0HXXTNGML B0HXY3BSR2 B0HSVN115H B0HWFHNC86 '
        'B0HV9BCGMS B0HVXJ24WT B0GX2WLP2B B0HKVWQPBF B0HP7NCZXH B0HP84JSJX').split()
PAGES = [*(f'books/{s}' for s in ('911', 'p911', '356', '944', 'boxster', 'gti', 'countach')),
         *(f'premium/{s}' for s in ('911', '356', 'boxster')), 'de/books/boxster_de']
A = r'<a\b[^>]*href="https://www\.amazon\.[a-z.]+/dp/(?:' + '|'.join(DEAD) + r')[^"]*"[^>]*>.*?</a>'
MAIL = '<a class="btn" href="mailto:hello@janwalkerbooks.com">{}</a>'

def clean(s, de):
    mail = MAIL.format('Schreiben Sie mir' if de else 'Write to me')
    s = re.sub(r'(<p>)' + A.replace('<a\\b', '<a id="rv"', 1) + '(</p>)', lambda m: m[1] + mail + m[2], s)          # кнопка отзыва на premium и посадочных
    s = re.sub(r'\s*<div class="buy">(?:\s*' + A + r')+\s*</div>(?:\s*<div class="note">[^<]*Amazon[^<]*</div>)?', '', s)   # блок покупки целиком
    s = re.sub(r'\s*' + A + r'\s*(?:—\s*)?(?:or|oder)\s+(<a href="/)', r' \1', s)                                     # «Get the book — or take the exam»
    s = re.sub(r'[ \t]*' + A, '', s)
    s = re.sub(r"var a=document\.getElementById\('rv'\);a\.href=.*?;a\.textContent=.*?\+d;", '', s)
    s = re.sub(r'<div class="rv-btns">\s*<div id="rv-main">.*?</div>\s*</div>(?=\s*</div>\s*</section>)', f'<div class="rv-btns">{mail}</div>', s, flags=re.S)
    s = re.sub(r"  function url\(d, a\).*?(?=  // Пришли по QR|  try \{\n    if \(location\.search)", "  var HCMODE = location.search.indexOf('r=hc') !== -1;\n", s, flags=re.S)
    s = re.sub(r'\s*<a class="cta" href="https://janwalkerbooks\.com/[^"]*"[^>]*>(?:Get the book|Zum Buch)</a>', '', s)   # вела сама на себя
    s = s.replace('Also in paperback and Kindle: <a', 'See also: <a')
    s = re.sub(r', "workExample": \{[^{}]*(?:' + '|'.join(DEAD) + r')[^{}]*\}', '', s)     # разметка Book для поиска
    for a in DEAD:
        s = s.replace(f'ASIN="{a}"', 'ASIN=""').replace(f'ASIN = "{a}"', 'ASIN = ""').replace(f'HC = "{a}"', 'HC = ""')
    return s

if __name__ == '__main__':
    for p in PAGES:
        f = D / p / 'index.html'
        old = f.read_text(); new = clean(old, p.startswith('de/'))
        left = [a for a in DEAD if a in new]
        if new != old: f.write_text(new)
        print(p, 'изменена' if new != old else 'без изменений', '| осталось:', left or 'нет')
