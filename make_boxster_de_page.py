#!/usr/bin/env python3
"""Полная немецкая страница Boxster из соседней gwagon_de. Адрес и #review остаются: на них ведёт QR из книги."""
import base64, io, re, sys
from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parent
T = Path('/Users/jexxx/kdp/tools/aplus-batch')
sys.path += [str(T), str(T / 'configs')]
from boxster_de import BOOK
KDP = Path('/Users/jexxx/kdp')
PB, KIN = 'B0HX12N5Z7', 'B0HX11XJ9W'
NAME = 'Porsche Boxster Trivia &amp; Fakten'
PITCH = ('Der Roadster, der half, ein berühmtes Werk aus der Krise zu ziehen: gezeichnet 1992, gebaut in Stuttgart und in Finnland, '
         'mit Motorproblem, einem Coupé namens Cayman und vier Kaimanen im Zoo. Neunzig geprüfte Fragen über vier Generationen, vom 986 bis zum 718.')

def uri(p, w, q):
    im = Image.open(p).convert('RGB'); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

s = (D / 'de/books/gwagon_de/index.html').read_text()
cover = KDP / 'paperback/boxster-de/boxster-de-ebook-cover.jpg'
first = re.search(r'data:image/jpeg;base64,[A-Za-z0-9+/=]+', s)
s = s[:first.start()] + uri(cover, 640, 82) + s[first.end():]          # герой; три соседа остаются
# тексты
old_sub = re.search(r'<p class="sub">(.*?)</p>', s, re.S).group(1)
s = s.replace(old_sub, PITCH)
s = re.sub(r'(name="description"|property="og:description"|name="twitter:description") content="[^"]*"', lambda m: f'{m[1]} content="{PITCH}"', s)
s = re.sub(r'("description":\s*)"(?:[^"\\]|\\.)*"', lambda m: f'{m[1]}"{PITCH}"', s)
rows = '\n'.join(f'<div class="part"><span class="num">{n}</span><span><span class="pt">{t}.</span> <span class="ps">{u}</span></span></div>' for n, t, u in BOOK['chapters'])
s, n = re.subn(r'<div class="parts">.*?</div></div>\n  </div>', f'<div class="parts">{rows}</div>\n  </div>', s, flags=re.S); assert n == 1
q = BOOK['sample_q']
opts = '\n'.join(f'<button class="opt"><span class="tag">{k}</span><span>{v}</span></button>' for k, v in q['options'])
new = f'''<div class="qtop">{q['location']}</div>
      <div class="qbody">
        <div class="q">{' '.join(q['prompt'])}</div>
        <div class="opts" id="opts">{opts}</div>
        <div class="stamp" id="stamp"></div>
        <div class="reveal" id="reveal">{' '.join(q['story'])}<br><b>Neunundachtzig weitere warten im Buch.</b> <a href="https://www.amazon.de/dp/{PB}" target="_blank" rel="noopener">Porsche Boxster Trivia bei Amazon holen &rarr;</a></div>
      </div>
    </div>'''
s, n = re.subn(r'<div class="qtop">.*?</div>\n      </div>\n    </div>', lambda m: new, s, flags=re.S); assert n == 1
s, n = re.subn(r'const CORRECT = \d+;', f"const CORRECT = {[k for k, _ in q['options']].index(q['correct'])};", s); assert n == 1
# ссылки и имена
s = re.sub(r'\s*<link rel="alternate" hreflang="es"[^>]*>', '', s)
s = re.sub(r'\s*<a class="vopt" href="/es/books/gwagon_es/"[^<]*</a>', '', s)
for a, b in (('B0HJWYHBSY', PB), ('B0HJWQWQF4', KIN), ('/books/gwagon/', '/books/boxster/'), ('/de/books/gwagon_de/', '/de/books/boxster_de/'),
             ('gwagon_de', 'boxster_de'), ('G-Klasse Trivia &amp; Fakten', NAME), ('G-Klasse Trivia & Fakten', 'Porsche Boxster Trivia & Fakten'),
             ('G-Klasse Trivia', 'Porsche Boxster Trivia')):
    s = s.replace(a, b)
left = re.findall(r'G-Klasse|Schah|G-Wagen|Graz|gwagon(?!_es)|W46\d|Papamobil', re.sub(r'data:image[^"\')]*', '', s))
assert not left, f'следы донора: {left}'
(D / 'de/books/boxster_de/index.html').write_text(s)
apd = D / 'aplus/boxster_de'; apd.mkdir(exist_ok=True)
for n, key, w in ((1, 'hero', 970), (5, 'gift', 700), (6, 'author', 700)):
    im = Image.open(T / f'out/boxster_de/v2/module{n}_{key}.png').convert('RGB')
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(apd / f'{n}.jpg', quality=82, optimize=True, progressive=True)
c = Image.open(cover).convert('RGB'); c.resize((1000, round(c.height * 1000 / c.width)), Image.LANCZOS).save(D / 'covers/boxster_de.jpg', quality=85)
assert '<section id="review">' in s
print('ok', len(s))
