raise SystemExit('СТАРЫЙ САЙТ, затрёт новый. Теперь: zsh ~/kdp/marketing/site/v3/site.sh')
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

def click(path, title): return f"if(window.goatcounter&&window.goatcounter.count)window.goatcounter.count({{path:'{path}',title:'{title}',event:true}})"

def cover(slug):   # обложка с именем, вырезана из фото объявления
    img = D / 'personal' / 'cover' / f'{slug}.jpg'; img.parent.mkdir(parents=True, exist_ok=True); src = SRC / 'out' / 'photos' / f'{slug}-1.jpg'
    if not img.exists() or img.stat().st_mtime < src.stat().st_mtime:
        im = Image.open(src).convert('RGB'); w, h = im.size
        im.crop((int(.19 * w), int(.135 * h), int(.815 * w), int(.845 * h))).resize((420, 596), 3).save(img, quality=80)
    return f'/personal/cover/{slug}.jpg'

def name(slug): return NAMES.get(slug) or re.search(r'Personalized (.+?) Trivia', json.loads((SRC / 'etsy' / f'{slug}.json').read_text())['title'])[1]

def dark_block(slug, v):   # страницы для QR новых книг: тёмный вид, как у premium
    return wrap(f'''<section id="personal" class="wrap" style="text-align:center;padding:0 0 70px">
<div class="kick">Personal Edition</div>
<h2>Give it with their name on the cover</h2>
<p class="lede" style="max-width:52ch;margin:14px auto 26px">Their name on the cover badge, your message on the title page, their own IQ certificate inside. Printed to order, one copy for one reader.</p>
<p><a href="{v['etsy']}" target="_blank" rel="noopener"><img src="{cover(slug)}" alt="{name(slug)}, Personal Edition with a name on the cover" width="260" height="369" loading="lazy" style="border-radius:4px"></a></p>
<p style="margin-top:22px"><a class="btn" href="{v['etsy']}" target="_blank" rel="noopener" onclick="{click('personal-etsy-' + slug, 'Personal Edition: Etsy click')}">Order it on Etsy</a></p>
</section>''')

def home_block():
    new = sorted(L, key=lambda s: (L[s]['live'], list(L).index(s)), reverse=True)[:12]
    items = ''.join(f'''<a href="{L[s]['etsy']}" target="_blank" rel="noopener" onclick="{click('personal-etsy-' + s, 'Personal Edition: Etsy click')}"><img src="{cover(s)}" alt="{name(s)}, Personal Edition" width="420" height="596" loading="lazy"><span>{name(s)}</span></a>''' for s in new)
    return wrap(f'''<section id="personal">
{CSS}
<style>
#personal .pg{{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:26px 20px;margin:0 0 34px}}
#personal .pg a{{color:inherit;text-decoration:none;text-align:center}}
#personal .pg img{{width:100%;height:auto;display:block;border-radius:4px;margin-bottom:8px;box-shadow:0 14px 24px -16px rgba(0,0,0,.5)}}
#personal .pb{{display:flex;gap:14px;justify-content:center;flex-wrap:wrap}}
@media(max-width:900px){{#personal .pg{{grid-template-columns:repeat(3,minmax(0,1fr));gap:20px 14px}}}}
</style>
  <div class="wrap">
    <div class="sec-head rv" style="text-align:center">
      <div class="kicker">Personal Editions · new on Etsy</div>
      <h2>A trivia book with their name on it</h2>
      <div class="rule" style="margin-left:auto;margin-right:auto"></div>
      <p class="sub" style="margin-left:auto;margin-right:auto">Name on the cover badge, your message on the title page, their own IQ certificate inside. Printed to order.</p>
    </div>
    <div class="pg">{items}</div>
    <div class="pb">
      <a class="btn primary" href="/personal/">See all {len(L)} books</a>
    </div>
  </div>
</section>''')

TOPICS = [s for s in ('trucker', 'mechanic', 'firefighter', 'tractor', 'motorcycle', 'hotrod', 'classic', 'rv') if s in L]
BRANDS = [s for s in ('toyota', 'ford', 'chevrolet', 'honda', 'jeep', 'bmw', 'dodge', 'nissan', 'subaru', 'mercedes', 'volkswagen', 'audi', 'cadillac', 'lexus', 'tesla', 'jdm') if s in L]

def shop_page():   # /personal/: все именные книги
    import make_premium_pages as m
    def grid(title, ks): return f'<section class="s"><div class="wrap"><h2>{title}</h2><div class="cards" style="grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:26px 20px">' + ''.join(
        f'''<a class="card" href="{L[s]['etsy']}" target="_blank" rel="noopener" onclick="{click('personal-etsy-' + s, 'Personal Edition: Etsy click')}"><img src="{cover(s)}" alt="{name(s)}, Personal Edition" width="420" height="596" loading="lazy"><div class="t">{name(s)}</div></a>''' for s in ks) + '</div></div></section>'
    rest = sorted((s for s in L if s not in TOPICS + BRANDS), key=lambda s: name(s).lower())
    head = m.HEAD.format(title='Personalized trivia books with their name on the cover — Jan Walker', css=m.CSS, path='/personal/', ogt='website', desc='Trivia books for car people, truckers, mechanics and riders, printed with their name on the cover and your message inside.', img='/personal/cover/lexus.jpg', extra='')
    (D / 'personal' / 'index.html').write_text('<!doctype html>\n<html lang="en">\n' + head + f'''<body>{m.NAV.replace(' class="on"', '')}
<main><div class="wrap" style="padding:54px 20px 34px"><div class="kick">Personal Editions</div><h1>Their name on the cover</h1><div class="rule"></div>
<p class="sub">Your message on the title page, their own IQ certificate inside, and the car on the cover in the color you pick.</p>
<p class="lede" style="margin-top:14px">{len(L)} trivia books. Choose one, and the order page on Etsy opens.</p></div>
{grid('For people', TOPICS)}{grid('By brand', BRANDS)}{grid('By model', rest)}</main>
{m.FOOT}</body></html>''', encoding='utf-8')
    f = D / 'sitemap.xml'; x = f.read_text(); u = 'https://janwalkerbooks.com/personal/'
    if u not in x: f.write_text(x.replace('</urlset>', f'  <url><loc>{u}</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>\n</urlset>'))

def put(path, block, anchor):
    t = path.read_text(encoding='utf-8')
    t = re.sub(r'<!--personal-->.*?<!--/personal-->\n', '', t, flags=re.S)
    assert anchor in t, (path, anchor)
    path.write_text(t.replace(anchor, block + anchor, 1), encoding='utf-8')

h = (D / 'index.html').read_text(encoding='utf-8')
cars = h[h.index('const CARS'):]; cars = cars[:cars.index('];')]
names = {s: re.sub(r'\s*Trivia$', '', t) for s, t in re.findall(r"slug:\s*'([^']+)',\s*t:\s*['\"]([^'\"]+)", cars)}
NAMES = {'challenger': 'Dodge Challenger', 'charger': 'Dodge Charger', 'viper': 'Dodge Viper', 'thunderbird': 'Ford Thunderbird', 'gt40': 'Ford GT40', 'corolla': 'Toyota Corolla', 'camry': 'Toyota Camry', 'defender': 'Land Rover Defender',
         'fjcruiser': 'Toyota FJ Cruiser', 'jdm': 'Japanese Cars', '300zx': 'Nissan 300ZX', 'miata2': 'Miata, Book 2', 'mercedes': 'Mercedes-Benz', 'classic': 'Classic Cars', 'integra': 'Acura Integra'}   # в объявлении имя короткое
ALIAS = {'civic-type-r': 'civic', 'jdm': 'japanese-car'}   # страница книги на сайте называется иначе, чем ключ листинга
for slug, v in L.items():
    p = D / 'books' / ALIAS.get(slug, slug) / 'index.html'
    if p.exists():
        s = p.read_text(encoding='utf-8'); full = '<section id="review">' in s
        put(p, book_block(slug, v) if full else dark_block(slug, v), '<section id="review">' if full else '<footer>')
    else: print('нет страницы книги', slug)
shop_page(); put(D / 'index.html', home_block(), '<section id="family">')
print('готово:', ', '.join(L))
