raise SystemExit('СТАРЫЙ САЙТ, затрёт новый. Теперь: zsh ~/kdp/marketing/site/v3/site.sh')
#!/usr/bin/env python3
"""Страницы /books/<path>/ для QR «Просьба об отзыве» в премиум-книгах, у которых такой страницы нет (QR вёл в 404).
Кнопка ведёт на карточку твёрдой на Amazon к блоку отзывов (не на форму: форма отдаёт тупик тем, у кого нет покупок).
  python3 make_review_landings.py"""
import make_premium_pages as m

# путь из QR в книге → (слаг /premium/, ASIN твёрдой)
LAND = {'p911': ('911', 'B0HSVN115H'), 'corvette': ('corvette', 'B0HSSSMJ4F'), 'gt40': ('gt40', 'B0HTC55HXQ'),
        'viper': ('viper', 'B0HTCDZ6LL'),
        'charger': ('charger', 'B0HV2YN3LV'), 'challenger': ('challenger', 'B0HV33814W'),
        '356': ('356', 'B0HWFHNC86'), 'thunderbird': ('thunderbird', 'B0HWFMKB3W')}
JS = '''<script>
(function(){var ASIN="%s",HOME="com";
var REG={US:'com',GB:'co.uk',DE:'de',AT:'de',CH:'de',FR:'fr',BE:'fr',ES:'es',IT:'it',NL:'nl',PL:'pl',SE:'se',AU:'com.au',NZ:'com.au',CA:'ca',JP:'co.jp',BR:'com.br',MX:'com.mx',IN:'in'};
var LNG={de:'de',fr:'fr',es:'es',it:'it',nl:'nl',pl:'pl',sv:'se',ja:'co.jp',pt:'com.br'};
var d=HOME;try{var l=(navigator.languages&&navigator.languages[0])||navigator.language||'',p=l.split('-');
if(p[1]&&REG[p[1].toUpperCase()])d=REG[p[1].toUpperCase()];else if(LNG[p[0]])d=LNG[p[0]];}catch(e){}
var a=document.getElementById('rv');a.href='https://www.amazon.'+d+'/dp/'+ASIN+'#customerReviews';a.textContent='Leave a review on amazon.'+d;
if(location.search.indexOf('r=1')!==-1){var send=function(){if(window.goatcounter&&window.goatcounter.count)window.goatcounter.count({path:'qr'+location.pathname.replace(/\\/$/,''),title:'QR из книги',event:true});else setTimeout(send,1200)};send()}})();
</script>'''
for path, (slug, asin) in LAND.items():
    b = next(x for x in m.BOOKS if x['slug'] == slug) if False else None
    title = {'911': 'Porsche 911', 'corvette': 'Corvette', 'gt40': 'GT40', 'viper': 'Viper', '300zx': '300ZX', 'charger': 'Charger', 'challenger': 'Challenger', '356': 'Porsche 356', 'thunderbird': 'Thunderbird'}[slug]
    head = m.HEAD.format(title=f'{title} Trivia & Fun Facts: leave a review — Jan Walker', css=m.CSS, path=f'/books/{path}/', ogt='website',
                         desc='Read it? One honest sentence helps the next reader find this book.', img=f'/premium/img/{slug}/front.jpg',
                         extra='<meta name="robots" content="noindex">\n')
    body = f'''<body>{m.NAV}
<main class="wrap" style="text-align:center;padding:48px 0 70px">
<img src="/premium/img/{slug}/front-s.jpg" alt="{title} Trivia &amp; Fun Facts, premium hardcover" width="260" style="border-radius:4px;box-shadow:0 18px 50px rgba(0,0,0,.5)">
<div class="kick" style="margin-top:28px">Already read it?</div>
<h1 style="font-size:clamp(28px,5vw,44px)">Tell the next reader</h1>
<p class="lede" style="max-width:52ch;margin:14px auto 26px">One honest sentence about the part you enjoyed helps this book more than any amount of advertising. Found an error? That matters even more: corrections reach the next edition.</p>
<p><a id="rv" class="btn" href="https://www.amazon.com/dp/{asin}#customerReviews" rel="noopener">Leave a review on amazon.com</a></p>
<p style="margin-top:22px"><a href="/premium/{slug}/">About this edition</a></p>
</main>
{m.FOOT}{JS % asin}</body></html>'''
    out = m.DEPLOY / 'books' / path; out.mkdir(parents=True, exist_ok=True)
    (out / 'index.html').write_text('<!doctype html>\n<html lang="en">\n' + head + body)
    print('ok', out)

# Новые книги до выхода (ASIN ещё нет): QR в книге уже напечатан, страница обязана открываться; ведёт на автора.
# Вышла на Amazon -> убрать отсюда и завести в LAND / make_premium_pages.BOOKS (30.12.2026)
SOON = {'rv': 'Ultimate RV Challenge', 'lexus': 'Ultimate Lexus Challenge', 'hotrod': 'Ultimate Hot Rod Challenge', 'tractor': 'Ultimate Tractor Challenge', 'firefighter': 'Ultimate Firefighter Challenge', 'classic': 'Ultimate Classic Car Challenge', 'motorcycle': 'Ultimate Motorcycle Challenge', 'mechanic': 'Ultimate Mechanic Challenge', 'trucker': 'Ultimate Trucker Challenge', 'audi': 'Ultimate Audi Challenge', 'nissan': 'Ultimate Nissan Challenge', 'dodge': 'Ultimate Dodge Challenge', 'mercedes': 'Ultimate Mercedes Challenge', 'volkswagen': 'Ultimate Volkswagen Challenge', 'honda': 'Ultimate Honda Challenge', 'chevrolet': 'Ultimate Chevrolet Challenge', 'ford': 'Ultimate Ford Challenge', 'c10': 'Chevy C10', 'bmw': 'Ultimate BMW Challenge', 'subaru': 'Ultimate Subaru Challenge', 'transam': 'Pontiac Trans Am', 'cadillac': 'Ultimate Cadillac Challenge', 'beetle': 'Volkswagen Beetle', 'chevelle': 'Chevrolet Chevelle', 'vwbus': 'Volkswagen Bus', 'mini': 'Mini Cooper', 'm3': 'BMW M3', 'corolla': 'Toyota Corolla', 'camry': 'Toyota Camry', 'defender': 'Land Rover Defender', 'fjcruiser': 'Toyota FJ Cruiser', 'jeep': 'Ultimate Jeep Challenge'}
for slug, title in SOON.items():
    full = title if title.startswith('Ultimate') else f'{title} Trivia & Fun Facts'
    for path in (f'premium/{slug}', f'books/{slug}'):
        head = m.HEAD.format(title=f'{full}: leave a review — Jan Walker', css=m.CSS, path=f'/{path}/', ogt='website',
                             desc='Read it? One honest sentence helps the next reader find this book.', img=f'/premium/img/{slug}/front.jpg',
                             extra='<meta name="robots" content="noindex">\n')
        body = f'''<body>{m.NAV}
<main id="review" class="wrap" style="text-align:center;padding:48px 0 70px">
<img src="/premium/img/{slug}/front-s.jpg" alt="{full.replace('&', '&amp;')}" width="260" style="border-radius:4px;box-shadow:0 18px 50px rgba(0,0,0,.5)">
<div class="kick" style="margin-top:28px">Already read it?</div>
<h1 style="font-size:clamp(28px,5vw,44px)">Tell the next reader</h1>
<p class="lede" style="max-width:52ch;margin:14px auto 26px">One honest sentence about the part you enjoyed helps this book more than any amount of advertising. Found an error? That matters even more: corrections reach the next edition.</p>
<p><a class="btn" href="https://www.etsy.com/shop/JanWalkerStore" rel="noopener">Bought it on Etsy? Leave a review there</a></p>
</main>
{m.FOOT}</body></html>'''
        out = m.DEPLOY / path; out.mkdir(parents=True, exist_ok=True)
        (out / 'index.html').write_text('<!doctype html>\n<html lang="en">\n' + head + body)
        print('ok', out)

import subprocess, sys   # страницы переписаны: вернуть на них кнопку Etsy, обновить главную и /personal/ (02.01.2027)
subprocess.run([sys.executable, str(m.DEPLOY / 'make_personal_block.py')], check=True)
