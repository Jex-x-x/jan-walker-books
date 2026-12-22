#!/usr/bin/env python3
"""Прототип новой главной (/preview/, noindex): тёмный гараж с фонариком. Книги берёт из index.html.  python3 make_preview.py"""
import json, re
from pathlib import Path
D = Path(__file__).parent
s = (D / 'index.html').read_text()
def shelf(n):
    b = s[s.index(f'const {n} = ['):]; b = b[:b.index('\n];')]
    out = []
    for m in re.finditer(r"slug: '([^']+)',\s*t: (['\"])(.*?)\2(.*?)hook:\s*(?:'((?:[^'\\]|\\.)*)'|\"([^\"]*)\")", b, re.S):
        out.append([m[1], re.sub(r'\s*Trivia\b', '', m[3]).replace(', Volume', ' Volume'), (m[5] or m[6]).replace("\\'", "'")])
    return out
MAKE = dict(niva='Lada', bronco='Ford', camaro='Chevrolet', integra='Honda', mr2='Toyota', gr86='Toyota', prelude='Honda', celica='Toyota', miata='Mazda', miata2='Mazda', rx7='Mazda', rx8='Mazda',
  evo='Mitsubishi', pajerosport='Mitsubishi', landcruiser='Toyota', countach='Lamborghini', boxster='Porsche', etype='Jaguar', z3='BMW', e30='BMW', nsx='Honda', ae86='Toyota', gti='Volkswagen', civic='Honda',
  toyota='Toyota', tesla='Tesla', german='Collections', italian='Collections', wrangler='Jeep', s2000='Honda', delorean='DeLorean', supra='Toyota', skyline='Nissan', wrx='Subaru', mustang='Ford', silverado='Chevrolet',
  gwagon='Mercedes', tacoma='Toyota', f150='Ford', tundra='Toyota', explorer='Ford', **{'944': 'Porsche', '350z': 'Nissan', '300zx': 'Nissan', '3000gt': 'Mitsubishi', '4runner': 'Toyota', 'japanese-car': 'Collections'})
NAME = dict(evo='Lancer Evolution', wrx='Subaru WRX', gr86='GR86 and BRZ', miata='MX-5 Miata', miata2='MX-5 Miata, volume 2')
cars = [dict(s=a, t=NAME.get(a, b), m=MAKE[a], h=re.split(r'(?<=[.!?])\s| — ', c)[0].rstrip('.'), u=f'/books/{a}/', c=f'/covers/{a}.jpg') for a, b, c in shelf('CARS') if (D / 'books' / a).is_dir()]
missing = [a for a, *_ in shelf('CARS') if not (D / 'books' / a).is_dir()]; print('без страницы:', missing)
have = {c['s'] for c in cars}
for a, t, m, h in [('911', 'Porsche 911', 'Porsche', 'A French carmaker objected to its first name'), ('356', 'Porsche 356', 'Porsche', 'It was first built by hand in a sawmill'), ('corvette', 'Corvette', 'Chevrolet', 'Its fibreglass body was meant to be a stopgap'),
                   ('charger', 'Charger', 'Dodge', 'It flopped, grew wings and became a TV star'), ('challenger', 'Challenger', 'Dodge', 'It came late, went away, and came back with a Demon'), ('viper', 'Viper', 'Dodge', 'The first one had no door handles'),
                   ('gt40', 'GT40', 'Ford', 'It began with a failed deal and an angry boss'), ('thunderbird', 'Thunderbird', 'Ford', 'Two seats, then four')]:
    cars.append(dict(s=a, t=t, m=m, h=h, u=f'/premium/{a}/', c=f'/premium/img/{a}/front-s.jpg', p=1))
for c in cars: assert (D / c['c'].lstrip('/')).exists(), c['c']
fam = [dict(s=a, t=t, h=h) for a, t, h in shelf('FAMILY')]
t = (D / 'preview' / 'template.html').read_text()
(D / 'preview' / 'index.html').write_text(t.replace('/*CARS*/[]', json.dumps(cars, ensure_ascii=False)).replace('/*FAM*/[]', json.dumps(fam, ensure_ascii=False)).replace('{{N}}', str(len(cars))))
print(len(cars), 'книг,', len(fam), 'семейных')
