#!/usr/bin/env python3
"""Personal Edition на сайте (Ян 12.12.2026): блок на страницах книг и карточка на главной.
Источник: /Users/jexxx/janwalker-etsy/personal_book/etsy/listings.json (slug -> {etsy, price_eur, live}); конвейер персональной
книги дописывает строку после каждого объявления. Идемпотентно: блоки между <!--personal--> и <!--/personal-->.
Цену и сроки доставки не пишем; слов «free» нет. Клик по кнопке = событие GoatCounter personal-etsy-<slug>.
Запуск: python3 make_personal_block.py   (потом check_review.py, коммит, push)"""
import json, re
from pathlib import Path
from PIL import Image

D = Path(__file__).parent
SRC = Path('/Users/jexxx/janwalker-etsy/personal_book')   # переехало 14.12
L = json.loads((SRC / 'etsy' / 'listings.json').read_text(encoding='utf-8'))
L = {k: v for k, v in L.items() if not k.startswith('_')}
SHOP = 'https://www.etsy.com/shop/JanWalkerStore'
CSS = """<style>
#personal .pe{display:grid;grid-template-columns:minmax(0,340px) minmax(0,1fr);gap:36px;align-items:center;max-width:860px;margin:0 auto}
#personal .pe img{width:100%;height:auto;display:block;border-radius:4px;box-shadow:0 18px 30px -18px rgba(0,0,0,.5)}
#personal .pe p{margin:0 0 14px}
#personal ul.pl{list-style:none;padding:0;margin:0 0 18px;display:flex;flex-wrap:wrap;gap:6px 18px}
#personal ul.pl a{color:inherit}
@media(max-width:640px){#personal .pe{grid-template-columns:1fr}}
</style>"""

def wrap(inner): return '<!--personal-->\n' + inner + '\n<!--/personal-->\n'

def book_block(slug, v):
    img = D / 'personal' / 'img' / f'{slug}.jpg'; img.parent.mkdir(parents=True, exist_ok=True)
    if not img.exists():
        im = Image.open(SRC / 'out' / 'photos' / f'{slug}-4.jpg').convert('RGB'); im.thumbnail((900, 1125)); im.save(img, quality=82)
    return wrap(f'''<section id="personal">
{CSS}
  <div class="wrap">
    <div class="sec-head" style="text-align:center">
      <div class="kicker">Personal Edition</div>
      <h2>Give it with their name on the cover</h2>
      <div class="rule" style="margin-left:auto;margin-right:auto"></div>
    </div>
    <div class="pe">
      <img src="/personal/img/{slug}.jpg" alt="Personal Edition: their name on the cover badge, your message on the title page, their own IQ certificate inside" loading="lazy">
      <div>
        <p>Their name on the cover badge, your message on the title page, their own IQ certificate inside. Printed to order, one copy for one reader.</p>
        <a class="btn primary" href="{v['etsy']}" target="_blank" rel="noopener" onclick="if(window.goatcounter&&window.goatcounter.count)window.goatcounter.count({{path:'personal-etsy-{slug}',title:'Personal Edition: Etsy click',event:true}})">Order the Personal Edition on Etsy</a>
      </div>
    </div>
  </div>
</section>''')

def home_block(cars):
    items = ''.join(f'<li><a href="/books/{s}/#personal">{cars.get(s, s)}</a></li>' for s in L)
    return wrap(f'''<section id="personal">
{CSS}
  <div class="wrap">
    <div class="sec-head rv" style="text-align:center">
      <div class="kicker">Personal Editions</div>
      <h2>A trivia book with their name on it</h2>
      <div class="rule" style="margin-left:auto;margin-right:auto"></div>
      <p class="sub">Name on the cover badge, your message on the title page, their own IQ certificate inside. Printed to order.</p>
    </div>
    <div style="text-align:center">
      <ul class="pl" style="justify-content:center">{items}</ul>
      <a class="btn primary" href="{SHOP}" target="_blank" rel="noopener" onclick="if(window.goatcounter&&window.goatcounter.count)window.goatcounter.count({{path:'personal-etsy-home',title:'Personal Edition: Etsy shop click',event:true}})">See the Personal Editions on Etsy</a>
    </div>
  </div>
</section>''')

def put(path, block, anchor):
    t = path.read_text(encoding='utf-8')
    t = re.sub(r'<!--personal-->.*?<!--/personal-->\n', '', t, flags=re.S)
    assert anchor in t, (path, anchor)
    path.write_text(t.replace(anchor, block + anchor, 1), encoding='utf-8')

h = (D / 'index.html').read_text(encoding='utf-8')
cars = h[h.index('const CARS'):]; cars = cars[:cars.index('];')]
names = {s: re.sub(r'\s*Trivia$', '', t) for s, t in re.findall(r"slug:\s*'([^']+)',\s*t:\s*['\"]([^'\"]+)", cars)}
ALIAS = {'civic-type-r': 'civic'}   # страница книги на сайте называется иначе, чем ключ листинга
for slug, v in L.items():
    p = D / 'books' / ALIAS.get(slug, slug) / 'index.html'
    if p.exists(): put(p, book_block(slug, v), '<section id="review">')
    else: print('нет страницы книги', slug)
put(D / 'index.html', home_block(names), '<section id="family">')
print('готово:', ', '.join(L))
