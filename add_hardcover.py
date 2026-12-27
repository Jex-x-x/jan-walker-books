#!/usr/bin/env python3
"""Hardcover-издание на странице книги: кнопка в герое + блок «Also in hardcover» с премиальным A+.

Страницы правятся точечно (см. make_pajerosport_page.py), поэтому отдельный идемпотентный шаг:
повторный запуск заменяет свой блок и кнопку, а не дублирует.

  python3 add_hardcover.py pajerosport
"""
import re, sys
from pathlib import Path
from PIL import Image

DEPLOY = Path(__file__).resolve().parent
OUT = Path('/Users/jexxx/kdp/tools/aplus-batch/out')

BOOKS = {   # slug на сайте: ASIN hardcover, папка премиального A+, название для alt
    'f150': dict(asin='B0HXXWKJ8S', aplus='f150-hc', title='Ford F-150 Trivia &amp; Fun Facts', q=120),
    'landcruiser': dict(asin='B0HX19Q4MN', aplus='landcruiser-hc', title='Land Cruiser Trivia &amp; Fun Facts', q=120),
    'niva': dict(asin='B0HX14B4QK', aplus='niva-hc', title='Lada Niva Trivia &amp; Fun Facts', q=120),
    'tacoma': dict(asin='B0HQ4XMNY1', aplus='tacoma-hc', title='Toyota Tacoma Trivia &amp; Fun Facts'),
    '300zx': dict(asin='B0HQ5DSC9X', aplus='z32-hc', title='300ZX Trivia &amp; Fun Facts'),
    '911': dict(asin='B0HSVN115H', aplus='p911-hc', title='Porsche 911 Trivia &amp; Fun Facts', q=120),
    'boxster': dict(asin='B0HXY1C5RL', aplus='boxster-hc', title='Porsche Boxster Trivia &amp; Fun Facts', q=120),
    'supra': dict(asin='B0HN5DKVJP', aplus='supra-hc', title='Toyota Supra Trivia &amp; Fun Facts'),
    'miata': dict(asin='B0HN5TTNRS', aplus='miata-hc', title='Mazda MX-5 Miata Trivia &amp; Fun Facts'),
    'wrx': dict(asin='B0HNN72HXM', aplus='wrx-hc', title='Subaru WRX Trivia &amp; Fun Facts'),
    'skyline': dict(asin='B0HNNTLVWQ', aplus='skyline-hc', title='Skyline GT-R Trivia &amp; Fun Facts'),
    'gwagon': dict(asin='B0HK4G1F5Z', aplus='gwagon-hc', title='G-Wagon Trivia &amp; Fun Facts'),
    'pajerosport': dict(asin='B0HK3BG73Y', aplus='pajerosport-hc', title='Pajero Sport Trivia &amp; Fun Facts'),
    '4runner': dict(asin='B0HPKVS16Q', aplus='4runner-hc', title='Toyota 4Runner Trivia &amp; Fun Facts'),
    's2000': dict(asin='B0HPL31ZQ3', aplus='s2000-hc', title='Honda S2000 Trivia &amp; Fun Facts'),
    'rx8': dict(asin='B0HR2SFK5B', aplus='rx8-hc', title='RX-8 Trivia &amp; Fun Facts'),
    'miata2': dict(asin='B0HR2ZZ351', aplus='miata2-hc', title='MX-5 Miata Trivia &amp; Fun Facts, Volume 2'),
}

slug = sys.argv[1]
B = BOOKS[slug]
page = DEPLOY / 'books' / slug / 'index.html'
s = page.read_text()

apd = DEPLOY / 'aplus' / slug
for n, key in [(1, 'hero'), (3, 'sample')]:
    im = Image.open(OUT / B['aplus'] / f'module{n}_{key}.png').convert('RGB')
    im.save(apd / f'hc-{n}.jpg', 'JPEG', quality=84, optimize=True, progressive=True)

url = f'https://www.amazon.com/dp/{B["asin"]}'
btn = f'<a class="btn ghost hc" href="{url}" target="_blank" rel="noopener">Hardcover</a>'
# стили .aplus-banners на странице привязаны к #aplus — свои, иначе на телефоне картинка 970 px распирает страницу
STYLE = ('<style>#hardcover .aplus-banners{max-width:900px;margin:40px auto 0;display:flex;flex-direction:column;gap:22px}'
         '#hardcover .aplus-banners img{width:100%;height:auto;display:block;border-radius:10px;border:1px solid var(--line);'
         'box-shadow:0 22px 44px -28px rgba(29,33,48,.42)}#hardcover .buy{margin-top:30px;display:flex;justify-content:center}</style>')
TXT = 'The questions of the paperback and thirty more, 120 in all, in a full-colour, matte-finish hardcover. Every part opens with its own full-page image.' if B.get('q') == 120 else 'The same ninety verified questions in a full-colour, matte-finish hardcover — and every part opens with its own full-page image.'
section = f'''<section id="hardcover">
  {STYLE}
  <div class="wrap">
    <div class="sec-head" style="text-align:center">
      <div class="kicker">Hardcover edition</div>
      <h2>Also in hardcover</h2>
      <div class="rule" style="margin-left:auto;margin-right:auto"></div>
      <p class="sub" style="margin-left:auto;margin-right:auto">{TXT}</p>
    </div>
    <div class="aplus-banners">
      <img src="/aplus/{slug}/hc-1.jpg" alt="{B['title']} hardcover — front cover and features" loading="lazy">
      <img src="/aplus/{slug}/hc-3.jpg" alt="{B['title']} hardcover — a full-page image opens each part" loading="lazy">
    </div>
    <div class="buy"><a class="btn primary" href="{url}" target="_blank" rel="noopener">Hardcover on Amazon</a></div>
  </div>
</section>

'''

# кнопка в герое — между Paperback и Kindle
s = re.sub(r'\s*<a class="btn ghost hc"[^>]*>[^<]*</a>', '', s)
m = re.search(r'(<div class="buy">\s*<a class="btn primary"[^>]*>[^<]*</a>)', s)
assert m, 'нет блока покупки в герое'
s = s[:m.end()] + '\n        ' + btn + s[m.end():]

# блок — после «A closer look», перед «What's inside»
s = re.sub(r'<section id="hardcover">.*?</section>\n\n', '', s, flags=re.S)
assert s.count('<section id="inside">') == 1
s = s.replace('<section id="inside">', section + '<section id="inside">')

assert s.count(url) == 2 and s.count('<section id="hardcover">') == 1
page.write_text(s)
print(page.relative_to(DEPLOY), 'OK', sorted(p.name for p in apd.iterdir()))
