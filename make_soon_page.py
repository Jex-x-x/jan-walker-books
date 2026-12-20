#!/usr/bin/env python3
"""Страница книги, которой ЕЩЁ НЕТ в продаже: /books/rx7/ и /books/ae86/.

Отличие от make_<slug>_page.py: у книги нет ASIN, поэтому кнопки «Paperback on
Amazon» и «Kindle edition» заменяются блоком «Coming soon», а ссылки на Amazon
внутри пробного вопроса и в JSON-LD ведут на саму страницу. Когда книга выйдет,
достаточно прогнать обычный make_<slug>_page.py с настоящими ASIN.

Почему не build.py: он брошен с 01.09.2026 и откатывает недели правок.

    python3 make_soon_page.py rx7
    python3 make_soon_page.py ae86
"""
import base64, io, json, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image

KDP = Path('/Users/jexxx/autopapyrus-kdp')
DEPLOY = Path(__file__).resolve().parent          # после переезда 14.12 сайт в ~/kdp/marketing/site/_deploy
SRC = DEPLOY / 'books' / 'gti' / 'index.html'      # донор: та же комплектация, вертикальный ролик

DONOR = dict(
    slug='gti', title_raw='Golf GTI Trivia & Fun Facts', short='Golf GTI Trivia',
    pb='B0HKVWQPBF', kin='B0GX2WLP2B',
    pitch=("Nobody at Volkswagen asked for it. A handful of employees built a fast Golf in the margins "
           "of their real jobs, without a project number, and showed it to management once it already "
           "existed. Ninety verified questions across eight generations — the injection system with "
           "no computer in it, the supercharged four-wheel-drive homologation special, the twelve years "
           "when the badge stopped meaning the fast one, and a N&uuml;rburgring record taken from far "
           "more expensive machinery."),
    leftovers=r'(?i)\b(?:golf|gti|volkswagen|wolfsburg)\b|\bMk[1-8]\b|B0HKVWQPBF|B0GX2WLP2B',
)

BOOKS = {
 'rx8': dict(
   title_raw='RX-8 Trivia & Fun Facts', short='RX-8 Trivia', book='rx8', aplus='rx8/v2',
   pitch=("A sports car with four doors, no pillar between them and an engine with no pistons. It sounds "
          "like a committee's compromise. A German engineer designed a rotary compressor in the 1920s, a "
          "motorcycle maker turned it into an engine, and a small Japanese company bet its future on it. "
          "Ninety verified questions across ten parts &mdash; the cockroach car and the condition for four "
          "doors, an exhaust moved to the side, the editions of four countries, and the only Le Mans win "
          "by a car without pistons."),
   parts=[('A Rotor in a Workshop.', 'Felix Wankel and the first car'),
          ("Devil's Fingernails.", 'The first Cosmos, 1961 to 1968'),
          ('Three Turns of the Shaft.', 'How a rotary engine counts'),
          ('The Cockroach Car.', 'How four doors were approved'),
          ('Four Doors, No Pillar.', 'A body that opens like a gate'),
          ('Renesis.', 'The exhaust that moved to the side'),
          ('A Name for Every Market.', 'Special editions, 2003 to 2008'),
          ('The Facelift and the Fix.', 'What changed in 2008'),
          ('The Only Rotary at Le Mans.', 'The 787B and the race of 1991'),
          ('The Last Rotary.', 'The end of the line, 2012')],
   quiz=dict(top='Q77  &middot;  PART 9  &middot;  THE ONLY ROTARY AT LE MANS',
             q='What makes the 787B win at Le Mans in 1991 unique?',
             opts=['Only win by a car without pistons', 'First win by an American team', 'First win in the rain', 'It was won with a hybrid'], correct=0,
             reveal=("Only win by a car without pistons &mdash; it won on reliability and fuel economy, not "
                     "outright speed. No other car without a piston engine has won the race since.")),
   also=[('rx7', 'RX-7 Trivia', 'rx7/rx7-ebook-cover.jpg'),
         ('miata', 'MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg'),
         ('nsx', 'NSX Trivia', 'nsx/nsx-ebook-cover.jpg'),
         ('z32', '300ZX Trivia', 'z32/z32-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon')),
 'miata2': dict(
   title_raw='MX-5 Miata Trivia & Fun Facts, Volume 2', short='MX-5 Miata Trivia, Volume 2', book='miata2', aplus='miata2/v2',
   pitch=("The roadster that reinvented an entire segment gets a second volume of what the first one left out. "
          "In Japan it was sold under a different badge entirely. An electric prototype was built in 1993 with "
          "a regional power company and never reached a showroom, and a windscreen-less concept followed in "
          "2009. A factory restoration programme for the very first car began in 2017. Ninety verified questions "
          "across ten parts &mdash; concepts that never left a trade-show stand, a fire that nearly ended a "
          "production run, the longest-running one-make race series recognised by Guinness World Records, and "
          "the cars built on its chassis under other names."),
   parts=[('Bugs in the Teeth.', 'A journalist, two studios and a prototype from Sussex'),
          ('Horse and Rider.', 'How the first car was engineered and shaped'),
          ('The Car Without a Badge.', 'A different badge in Japan, 1989 to 1998'),
          ('Made for One Country.', 'Special editions from Britain to the Philippines'),
          ('Boost, Buybacks and a Fire.', "The second generation's strangest stories"),
          ('Never Built.', 'Concepts and one-offs, 1993 to 2016'),
          ('Factory Fresh at Thirty.', 'A factory restoration programme for the first car'),
          ('Still Getting Better.', 'The fourth generation after its launch'),
          ('Racing for Everyone.', "From a journalists' enduro to a $200,000 prize"),
          ('In Other Clothes.', 'Cars built on the Roadster, and the last questions')],
   quiz=dict(top='Q75  &middot;  PART 9  &middot;  RACING FOR EVERYONE',
             q='In 2024 Guinness World Records recognised the Media 4-Hour race for what?',
             opts=['The longest-running one-make car racing series', 'The most cars in one race', 'The longest race for production cars', 'The most journalists on one grid'], correct=0,
             reveal=("The longest-running one-make car racing series &mdash; the 2024 race was the 35th, held almost "
                     "every year since 1989 with every car at standard specification.")),
   also=[('miata', 'MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg'),
         ('rx8', 'RX-8 Trivia', 'rx8/rx8-ebook-cover.jpg'),
         ('s2000', 'S2000 Trivia', 's2000/s2000-ebook-cover.jpg'),
         ('boxster', 'Porsche Boxster Trivia', 'boxster/boxster-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon')),
 'countach': dict(
   allow=['Lamborghini'],
   title_raw='Lamborghini Countach Trivia & Fun Facts', short='Lamborghini Countach Trivia', book='countach', aplus='countach',
   pitch=("It began in 1970 as a project called LP112. A designer at Bertone drew the wedge, a prototype appeared "
          "at Geneva in 1971, and for sixteen years it decided what a supercar should look like. Ninety verified "
          "questions &mdash; the name nobody can pin down, the doors borrowed from a concept car, the periscope in "
          "the roof, the Formula One owner who wanted more, and the 112 that came back in 2021."),
   parts=[("The Miura's Successor.", "Sant'Agata, 1963 to 1974"),
          ('The Name and the Doors.', 'An exclamation and a hinge at the front'),
          ('The Wedge.', 'A tube frame, aluminium skin and a periscope'),
          ('The LP400.', 'The first production cars, 1974 to 1978'),
          ('The LP400 S and Wolf.', 'Wide tyres and a Formula One owner'),
          ('Five Litres and Four Valves.', 'The LP500 S and the Quattrovalvole'),
          ('The 25th Anniversary.', 'The final cars, 1988 to 1990'),
          ('One-Offs and Specials.', 'Turbos, race cars and a testbed'),
          ('The Man Who Drew It.', 'Marcello Gandini, 1938 to 2024'),
          ('After the Countach.', 'The successors and the LPI 800-4')],
   quiz=dict(top='Q24  &middot;  PART 3  &middot;  THE WEDGE',
             q='What did the roof-mounted periscope of the LP400 do?',
             opts=['It gave a view to the rear', 'It cooled the engine', 'It held the aerial', 'It lit the road ahead'], correct=0,
             reveal=("It gave a view to the rear &mdash; the system came from a safety project, and it let the driver "
                     "see behind a car with almost no rear window. Later cars used conventional mirrors.")),
   also=[('boxster', 'Porsche Boxster Trivia', 'boxster/boxster-ebook-cover.jpg'),
         ('etype', 'E-Type Trivia', 'etype/etype-ebook-cover.jpg'),
         ('nsx', 'NSX Trivia', 'nsx/nsx-ebook-cover.jpg'),
         ('supra', 'Toyota Supra Trivia', 'supra/supra-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon')),
 'boxster': dict(
   allow=['Porsche'],
   title_raw='Porsche Boxster Trivia & Fun Facts', short='Porsche Boxster Trivia', book='boxster', aplus='boxster',
   pitch=("In the early 1990s Porsche was in trouble, and a sketch from 1992 became the roadster that helped pull it "
          "out. Ninety verified questions &mdash; a name made of boxer and Speedster, the plant on the coast of "
          "Finland, the bearing that ended up in a class action, a coup&eacute; named after a reptile, and the "
          "last cars of 2025."),
   parts=[('The Rescue Mission.', 'A company in trouble, a sketch from 1992'),
          ('A Name and a Family Tree.', 'Boxer plus Speedster, the 550 and 718'),
          ('Stuttgart and Finland.', 'Where the cars were built, 1995 to 2011'),
          ('The 986.', 'Two and a half litres, 1996 to 2004'),
          ('The Boxster S.', 'Three and a half litres, 2000 to 2004'),
          ('The Engine Problem.', 'Liners, blocks and a bearing'),
          ('The 987.', 'Round dials and a canvas-roof Spyder'),
          ('The Cayman.', 'A roof, a reptile and a zoo'),
          ('The 981.', 'Longer, stiffer and lighter'),
          ('The 718 and After.', 'Four cylinders and an ending, 2025')],
   quiz=dict(top='Q65  &middot;  PART 8  &middot;  THE CAYMAN',
             q="What did Porsche adopt at Stuttgart's Wilhelma Zoo when the Cayman reached dealers?",
             opts=['Four caimans', 'A pair of penguins', 'A flock of ravens', 'A stable of horses'], correct=0,
             reveal=("Four caimans &mdash; the coup&eacute; was named after the reptile, and the adoption was a "
                     "marketing gesture tied to the name.")),
   also=[('countach', 'Lamborghini Countach Trivia', 'countach/countach-ebook-cover.jpg'),
         ('miata', 'Mazda MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg'),
         ('z3', 'Z3 Trivia', 'z3/z3-ebook-cover.jpg'),
         ('s2000', 'S2000 Trivia', 's2000/s2000-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon')),
 'landcruiser': dict(
   title_raw='Land Cruiser Trivia & Fun Facts', short='Land Cruiser Trivia', book='landcruiser', aplus='landcruiser/v2',
   pitch=("In 1951 a small four-wheel-drive prototype climbed further up Mount Fuji than any vehicle had gone "
          "before, and the police quickly ordered 289. Ninety verified questions across ten parts &mdash; a name "
          "born in a trademark complaint, the first vehicle built abroad, the wagon owners called the Moose, the "
          "workhorse that never retired, a V8 that started an argument, nine Dakar class wins in a row and ten "
          "million sold."),
   parts=[('Before the Name.', 'A wartime truck, a police order and a mountain'),
          ('The Name.', 'A trademark complaint and the first exports'),
          ('The Forty.', 'The shape everyone draws, 1960 to 1984'),
          ('The Moose.', 'The first real station wagon, 1967'),
          ('The Sixty.', 'Air conditioning and a million sales'),
          ('The Seventy.', 'The workhorse that would not retire'),
          ('The Eighty.', 'The rounded one, 1990 to 1997'),
          ('The Hundred.', 'A V8 and an argument, 1998 to 2007'),
          ('The Two Hundred.', 'Crawl control and a desert class'),
          ('The Three Hundred.', 'Lighter, V6, and ten million sold')],
   quiz=dict(top='Q47  &middot;  PART 6  &middot;  THE SEVENTY',
             q='What was special about the seats in the back of the Troop Carrier?',
             opts=['They faced inwards', 'They faced backwards', 'They folded into the roof', 'There were none'], correct=0,
             reveal=("They faced inwards &mdash; the Troop Carrier was a long hard top with inward-facing rear seats, "
                     "and from 1999 it carried the model number 78.")),
   also=[('4runner', '4Runner Trivia', '4runner/4runner-ebook-cover.jpg'),
         ('tacoma', 'Tacoma Trivia', 'tacoma/tacoma-ebook-cover.jpg'),
         ('supra', 'Supra Trivia', 'supra/supra-ebook-cover.jpg'),
         ('wrx', 'WRX Trivia', 'wrx/wrx-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon')),
 'evo': dict(
   title_raw='Lancer Evolution Trivia & Fun Facts', short='Lancer Evolution Trivia', book='evo', aplus='evo/v2',
   pitch=("It began because a rulebook demanded it. When a wild class of rallying was banned, the new top class "
          "asked for a road car with a turbocharged two-litre engine and four-wheel drive, sold by the thousand. "
          "Ninety verified questions &mdash; the engine from 1980, the 280 PS agreement, the cars that sold out in "
          "three days, four titles in a row, the first automatic, a British version that kept pace with an Italian "
          "supercar, and the tenth and final Evolution."),
   parts=[('Before the Evolution.', 'A banned class and a family saloon'),
          ('The First Evolutions.', "A Galant's heart in a Lancer, 1992"),
          ('The Third Evolution.', 'A new nose and a four from 1980'),
          ('The Fourth Evolution.', 'An engine turned round, 1996'),
          ('Wider and Cooler.', 'The Evolution V and VI, 1998 to 1999'),
          ('The Flying Finn.', 'Four titles in a row, 1996 to 1999'),
          ('New Rules.', 'The first automatic and a new rule book'),
          ('Evolution Goes West.', 'America and the FQ-400, 2003 to 2005'),
          ('The Last of the 4G63.', 'MIVEC and a wagon, 2005 to 2007'),
          ('The Tenth and Final.', 'A new engine, then the end, 2016')],
   quiz=dict(top='Q31  &middot;  PART 4  &middot;  THE FOURTH EVOLUTION',
             q='How long did the 6,000 Evolution IVs take to sell out in Japan?',
             opts=['Three days', 'Three weeks', 'Three months', 'Three years'], correct=0,
             reveal=("Three days &mdash; all of them were gone three days after the car went on sale in 1996, a sign "
                     "of the demand the Evolution had built up.")),
   also=[('wrx', 'WRX Trivia', 'wrx/wrx-ebook-cover.jpg'),
         ('supra', 'Supra Trivia', 'supra/supra-ebook-cover.jpg'),
         ('s2000', 'S2000 Trivia', 's2000/s2000-ebook-cover.jpg'),
         ('miata', 'MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon')),
 'rx7': dict(
   title_raw='RX-7 Trivia & Fun Facts', short='RX-7 Trivia', book='rx7', aplus='rx7',
   pitch=("Mazda licensed an engine in 1961 that scored deep marks into its own housings within hours "
          "of running. NSU gave up on it. Citro&euml;n gave up on it. Mazda spent seventeen years making "
          "it durable, then built a low two-seat coup&eacute; around it and sold that car for twenty-four "
          "years. Ninety verified questions across three generations — the seals that nearly ended it, "
          "the pair of turbochargers brought in one after the other, and the four-rotor prototype that "
          "won Le Mans outright."),
   parts=[('The Engine Mazda Kept.', 'Licensed in 1961, still broken in 1967'),
          ('SA22C.', 'March 1978, about a thousand kilograms'),
          ('FC3S.', 'Turbochargers, and an intercooler in the bonnet'),
          ('FD3S.', 'The shape, and two turbos in sequence'),
          ('How a Rotary Works.', 'Three seals per rotor, one moving part each'),
          ('Le Mans 1991.', 'The 787B, and the rule written before it'),
          ('Racing Everywhere.', 'A hundred IMSA wins, spread over years'),
          ('What Owners Argue About.', 'Oil, compression, and rebuild intervals'),
          ('On Screen.', 'How the shape outlived the production run'),
          ('What They Cost Now.', 'Why the last ones went past the first')],
   quiz=dict(top='Q46  &middot;  PART 6  &middot;  LE MANS 1991',
             q='Which Mazda won Le Mans outright in 1991?',
             opts=['RX-7 GTO', '767B', 'RX-792P', '787B'], correct=3,
             reveal=("The 787B — a closed Group C prototype, not a version of the road car. The 767B came "
                     "before it and the RX-792P after; neither won. Saying that the RX-7 won Le Mans turns "
                     "a real win into a false sentence.")),
   also=[('civic', 'Civic Type R Trivia', 'civic-type-r/civic-type-r-ebook-cover.jpg'),
         ('gti', 'Golf GTI Trivia', 'gti/gti-ebook-cover.jpg'),
         ('miata', 'Mazda MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg'),
         ('supra', 'Toyota Supra Trivia', 'supra/supra-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 'nsx': dict(
   title_raw='NSX Trivia & Fun Facts', short='NSX Trivia', book='nsx', aplus='nsx/v2',
   pitch=("Most supercars are built to be admired. This one was built to be used. In 1984 Honda "
          "commissioned a mid-engine concept car from Pininfarina, and the project that grew out of it "
          "set itself an unusual target: a car that could be measured against Ferrari, but that an "
          "ordinary person could drive every day. Ninety verified questions &mdash; the all-aluminium "
          "body, what Senna really did at the N&uuml;rburgring, the first Type R, and the racing car "
          "that won its class at Le Mans."),
   parts=[('From HP-X to NS-X.', 'A concept with no doors, and a name'),
          ('Aluminium and Hands.', 'The body and the factory built for it'),
          ('Senna and the Ring.', 'How the chassis was made stiff'),
          ('The V6.', 'Three litres, four valves, titanium'),
          ('The Everyday Supercar.', 'Visibility, hardware, daily use'),
          ('The First Type R.', '1992 and 2002: when Honda took things out'),
          ('Fifteen Years of Updates.', 'Targa, 3.2 litres, fixed headlights'),
          ('Le Mans and Beyond.', 'The NSX as a racing car'),
          ('The Second NSX.', 'Hybrid, built in Ohio'),
          ('Honda&rsquo;s Racing Roots.', 'The company behind the car')],
   quiz=dict(top='Q21  &middot;  PART 3  &middot;  SENNA AND THE RING',
             q='What word did Senna use about the NSX prototype&rsquo;s body after driving it?',
             opts=['Fragile', 'Perfect', 'Heavy', 'Loud'], correct=0,
             reveal=("Fragile. According to Honda&rsquo;s own account, Senna said he was not sure he could "
                     "give advice about a mass-production car, but that he felt it was a little fragile. "
                     "The team took it seriously and set a tougher stiffness target for the body.")),
   also=[('civic', 'Civic Type R Trivia', 'civic-type-r/civic-type-r-ebook-cover.jpg'),
         ('rx7', 'RX-7 Trivia', 'rx7/rx7-ebook-cover.jpg'),
         ('ae86', 'AE86 Trivia', 'ae86/ae86-ebook-cover.jpg'),
         ('miata', 'Mazda MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 '300zx': dict(
   title_raw='300ZX Trivia & Fun Facts', short='300ZX Trivia', book='z32', aplus='z32/v2',
   pitch=("A sports car was drawn in 1984 that Nissan did not sell until 1989. Toshio Yamashita began the "
          "Z32, a Cray-2 supercomputer helped shape its body, and it carried a 3.0-litre V6 with two "
          "turbochargers. Ninety verified questions &mdash; who drew it, the four-wheel steering, the "
          "Super Bowl commercial Nissan pulled after one showing, and the racing 300ZX that won "
          "Daytona outright."),
   parts=[('Mr. K and the Z.', 'From the 240Z to the V6 300ZX'),
          ('Drawn in 1984.', 'The design, the MID4 and a supercomputer'),
          ('Three Litres, Two Turbos.', 'The VG30 engines and the 280 PS limit'),
          ('Steering with Four Wheels.', 'Super HICAS, suspension and brakes'),
          ('Many Shapes, Many Markets.', 'Bodies, trims and where they were built'),
          ('Launch, Awards and Sales.', '1990 to 1996, and the price that rose'),
          ('The Ad Nissan Pulled.', 'A Super Bowl spot, toys and a Lamborghini'),
          ('From Lime Rock to Daytona.', 'Racing 300ZXs, 1985 to 1995'),
          ('Tuners and Special Editions.', 'SR-71, SMZ and the Bonneville record'),
          ('The Last Z32.', 'What came after, and what did not')],
   quiz=dict(top='Q56  &middot;  PART 7  &middot;  THE AD NISSAN PULLED',
             q='How many times did Nissan&rsquo;s Ridley Scott Super Bowl commercial run?',
             opts=['Once', 'Twice', 'Ten times', 'Throughout the whole 1990 season'], correct=0,
             reveal=("Once. Nissan aired the commercial during the Super Bowl and did not repeat it; "
                     "safety groups objected, and the company defended the spot as clearly fanciful.")),
   also=[('civic', 'Civic Type R Trivia', 'civic-type-r/civic-type-r-ebook-cover.jpg'),
         ('nsx', 'NSX Trivia', 'nsx/nsx-ebook-cover.jpg'),
         ('rx7', 'RX-7 Trivia', 'rx7/rx7-ebook-cover.jpg'),
         ('ae86', 'AE86 Trivia', 'ae86/ae86-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 'etype': dict(
   allow=['Jaguar'],
   title_raw='E-Type Trivia & Fun Facts', short='E-Type Trivia', book='etype', aplus='etype',
   pitch=("The E-Type began as a racing car with the racing taken out. Jaguar won Le Mans five times with the "
          "C-Type and the D-Type, and in March 1961 it unveiled the road car in Geneva, claiming 150 mph at about "
          "half the price of its exotic rivals. About 72,500 were built before production ended in 1974. Ninety "
          "verified questions &mdash; the man who drew it with slide rules, the XK engine, the Series 1, 2 and 3, the "
          "V12, the Lightweight and the electric E-type Zero."),
   parts=[('From Le Mans to the Road.', 'The C-Type, the D-Type and the XKSS'),
          ('The Man Who Drew It.', 'Malcolm Sayer and William Lyons'),
          ('Geneva, March 1961.', 'The launch and the claims'),
          ('The XK Engine and the Gearbox.', '3.8 litres, then 4.2'),
          ('Series 1 Cars.', 'Glass headlights, 1961 to 1967'),
          ('Series 1&frac12; and Series 2.', 'American safety rules, 1967 to 1971'),
          ('Series 3 and the V12.', 'The last E-Types, 1971 to 1974'),
          ('Racing Specials and Rarities.', 'The Lightweight and the XJ13'),
          ('Prices and Numbers.', 'What it cost, what it fetches, how many'),
          ('The Legend and the Ultimate Fan Challenge.', '1996 to today')],
   quiz=dict(top='Q47  &middot;  PART 6  &middot;  GLASS HEADLIGHTS',
             q='What was removed from the Series 2 headlights?',
             opts=['The bulbs', 'The chrome surround', 'The glass covers', 'The indicators'], correct=2,
             reveal=("The glass covers. They were removed from cars everywhere, largely because of American "
                     "safety rules, and the Series 1½ of 1967 and 1968 is what owners call the cars in between.")),
   also=[('vwbus', 'Microbus Trivia', 'vwbus/vwbus-ebook-cover.jpg'),
         ('e30', 'E30 Trivia', 'e30/e30-ebook-cover.jpg'),
         ('z3', 'Z3 Trivia', 'z3/z3-ebook-cover.jpg'),
         ('miata', 'Mazda MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 'vwbus': dict(
   allow=['Volkswagen'],
   title_raw='Microbus Trivia & Fun Facts', short='Microbus Trivia', book='vwbus', aplus='vwbus',
   pitch=("In April 1947 a Dutch importer drew a van with the driver at the very front and a payload of "
          "690 kilograms, and the sketch became the most recognisable vehicle in the world. Volkswagen says "
          "13 million Transporters have been sold since 1950, in five countries. Ninety verified questions "
          "&mdash; the Splittie and the 23-window Samba, the camper conversions, a Vanagon with a Porsche "
          "engine, the Chicken Tax, and the electric successor."),
   parts=[('The Sketch.', 'An importer, a doodle, 1947 to 1950'),
          ('The Splittie.', 'The first generation, 1950 to 1967'),
          ('The Samba.', 'Twenty-three windows and a sunroof'),
          ('The Bay Window.', 'The second generation, 1967 to 1979'),
          ('The Camper.', 'Westfalia and the pop-up roof'),
          ('The Vanagon.', 'Square, water-cooled, four-wheel drive'),
          ('The Front-Engined Bus.', 'The T4, 1990 to 2003'),
          ('Around the World.', 'Brazil, Mexico and the last Kombi'),
          ('The Counterculture and the Chicken Tax.', 'A tariff and a symbol'),
          ('The Ultimate Fan Challenge.', 'From the T5 to the electric ID. Buzz')],
   quiz=dict(top='Q73  &middot;  PART 9  &middot;  THE CHICKEN TAX',
             q='What rate did the Chicken Tax put on imported light trucks?',
             opts=['4%', '10%', '25%', '50%'], correct=2,
             reveal=("25 per cent &mdash; introduced in January 1964 as retaliation for European tariffs on "
                     "American chicken. The van counted as a light truck, so it was hit too.")),
   also=[('e30', 'E30 Trivia', 'e30/e30-ebook-cover.jpg'),
         ('z3', 'Z3 Trivia', 'z3/z3-ebook-cover.jpg'),
         ('miata', 'Mazda MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg'),
         ('supra', 'Toyota Supra Trivia', 'supra/supra-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 'e30': dict(
   title_raw='E30 Trivia & Fun Facts', short='E30 Trivia', book='e30', aplus='e30/v2',
   pitch=("The most famous car in this book has four cylinders, not six. BMW built about 2.3 million E30s "
          "between 1982 and 1994, and from one of them, made under a racing rule, it produced a road car "
          "that won the championships it was designed for. Ninety verified questions &mdash; the M3 and "
          "its homologation rule, Camshaft Paul and the S14 engine, the touring-car titles, and the "
          "tuner that became a manufacturer."),
   parts=[('The Compact BMW.', 'From the 1975 3 Series to the E30'),
          ('Bodies and Engines.', 'The E30 range, 1982 to 1994'),
          ('Made for Other Markets.', 'America, South Africa and the tax specials'),
          ('A Racing Car with a Number Plate.', 'The M3, 1985 to 1991'),
          ('Four Cylinders, Six-Cylinder Genes.', 'The S14 engine'),
          ('Touring Cars.', 'DTM, Europe and the world, 1987 to 1992'),
          ('Endurance and Bragging Rights.', 'N&uuml;rburgring, Spa and Macau'),
          ('Alpina.', 'The tuner that became a manufacturer'),
          ('The M Division.', 'The people who built the engines'),
          ('What Came After.', 'The E36 and the E30&rsquo;s design DNA')],
   quiz=dict(top='Q39  &middot;  PART 5  &middot;  FOUR CYLINDERS, SIX-CYLINDER GENES',
             q='What was Paul Rosche&rsquo;s nickname, because of his early specialisation in camshaft calculation?',
             opts=['Piston Paul', 'Turbo Paul', 'Crank Paul', 'Camshaft Paul'], correct=3,
             reveal=("Camshaft Paul &mdash; in German, Nocken-Paul. Rosche ran BMW&rsquo;s racing-engine "
                     "development, led the S14, and retired in 1999 at the age of 65.")),
   also=[('civic', 'Civic Type R Trivia', 'civic-type-r/civic-type-r-ebook-cover.jpg'),
         ('nsx', 'NSX Trivia', 'nsx/nsx-ebook-cover.jpg'),
         ('300zx', '300ZX Trivia', 'z32/z32-ebook-cover.jpg'),
         ('ae86', 'AE86 Trivia', 'ae86/ae86-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 'z3': dict(
   title_raw='Z3 Trivia & Fun Facts', short='Z3 Trivia', book='z3', aplus='z3/v2',
   pitch=("BMW paid nothing for the Z3&rsquo;s part in a Bond film, and the placement turned into one of the "
          "most successful of 1995. The little roadster was built in South Carolina, not Germany, and "
          "a hundred replicas of the film car went through a Christmas catalogue. Ninety verified questions "
          "&mdash; the Z1 that came before it, the Spartanburg plant, the engine range from fours to the "
          "M Roadster, and the Coupe nicknamed the clown shoe."),
   parts=[('The Roadster Before It.', 'The Z1 and the Fun Car, 1985 to 1992'),
          ('Drawn in Munich.', 'The Fun Car, the board and the E36 underneath'),
          ('Built in Carolina.', 'Spartanburg, South Carolina, 1992 to 2002'),
          ('The Spy&rsquo;s Car.', 'GoldenEye, 1995'),
          ('A Hundred Cars for the Catalogue.', 'The launch and the 007 Edition'),
          ('Fours and Sixes.', 'The engine range, 1995 to 2002'),
          ('The M Roadster.', 'The Z3 M, 1997 to 2002'),
          ('The Clown Shoe.', 'The Z3 Coup&eacute;, 1997 to 2002'),
          ('Prototypes, Specials and Totals.', 'V12, MotoGP and the final count'),
          ('Owners and the Last Car.', 'The club, the Homecoming and the Z4')],
   quiz=dict(top='Q31  &middot;  PART 4  &middot;  THE SPY&rsquo;S CAR',
             q='How much did BMW pay for the placement of the Z3 in the film?',
             opts=['About $1 million', 'About $10 million', 'About $50 million', 'Nothing'], correct=3,
             reveal=("Nothing. No money changed hands: BMW tied the film to the car&rsquo;s launch "
                     "campaign instead, and it had script approval.")),
   also=[('civic', 'Civic Type R Trivia', 'civic-type-r/civic-type-r-ebook-cover.jpg'),
         ('e30', 'E30 Trivia', 'e30/e30-ebook-cover.jpg'),
         ('miata', 'Mazda MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg'),
         ('rx7', 'RX-7 Trivia', 'rx7/rx7-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 'ae86': dict(
   title_raw='AE86 Trivia & Fun Facts', short='AE86 Trivia', book='ae86', aplus='ae86',
   pitch=("Toyota did not set out to build a legend. Retooling a plant for front-wheel drive ran to more "
          "than a hundred and twenty billion yen, so the conversion went in stages and one coup&eacute; "
          "was left on the old rear-drive platform. Ninety verified questions — one car sold under two "
          "names with two different faces, the engine Yamaha helped design, and the comic that arrived "
          "eight years after the last one was built."),
   parts=[('The Last Rear-Drive Coupe.', 'Kept because retooling cost too much'),
          ('Reading the Code.', 'A for engine, E for Corolla, 8 for the series'),
          ('4A-GE.', 'Sixteen valves, two cams, a Yamaha head'),
          ('What America Got.', 'GT-S and SR5: same shell, different engine'),
          ('Tsuchiya and Drifting.', 'A 1987 video, and the licence it nearly cost'),
          ('Racing.', 'Two British touring car titles, on 1.6 litres'),
          ('Initial D.', 'A comic that began eight years too late'),
          ('What Owners Argue About.', 'Codes, axles and forty-year-old shells'),
          ('The Second Coming.', 'One car, four badges, twenty-five years later'),
          ('What They Cost Now.', 'From scrap value to auction catalogue')],
   quiz=dict(top='Q15  &middot;  PART 2  &middot;  READING THE CODE',
             q='What is the difference between an AE85 and an AE86?',
             opts=['The body shape', 'The engine fitted', 'The country of assembly', 'The number of doors'],
             correct=1,
             reveal=("The engine fitted. The shells are shared, but the AE85 has the smaller unit, drum "
                     "rear brakes, a different gearbox and no limited-slip differential. Buyer&rsquo;s "
                     "guides have warned for years that the badges can be swapped.")),
   also=[('civic', 'Civic Type R Trivia', 'civic-type-r/civic-type-r-ebook-cover.jpg'),
         ('supra', 'Toyota Supra Trivia', 'supra/supra-ebook-cover.jpg'),
         ('miata', 'Mazda MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg'),
         ('wrx', 'Subaru WRX Trivia', 'wrx/wrx-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 'celica': dict(
   title_raw='Celica Trivia & Fun Facts', short='Celica Trivia', book='celica', aplus='celica/v2',
   pitch=("For sixteen years the Celica was a rally weapon. For the sixteen years either side of that, it was "
          "something much quieter. In 1995, FIA scrutineers found a hidden device in the turbo plumbing of "
          "Toyota&rsquo;s works rally car &mdash; a spring-loaded restrictor plate that let more air reach the "
          "turbo than the rules allowed. FIA president Max Mosley called it the most ingenious thing he had "
          "seen in thirty years of motorsport, right before banning the team for a year. Ninety verified "
          "questions across ten parts &mdash; the secret name it shared with the Supra, three World Rally "
          "Championship titles, and the engine the final Celica shared with a Lotus Elise."),
   parts=[('The Celestial Coupe.', 'A halo car\u2019s affordable echo, 1970'),
          ('Growing Up.', 'Second and third generations, 1978 to 1985'),
          ('King of Africa.', 'The Twin-Cam Turbo and Group B, 1981 to 1985'),
          ('The Split.', 'Front-wheel drive, and the Celica/Supra split'),
          ('Three Titles.', 'The ST185 GT-Four, 1989 to 1994'),
          ('The Device.', 'The ST205, the scandal, and the ban'),
          ('Breaking Clean.', 'No turbo, no all-wheel drive, 2000 to 2006'),
          ('Seven Codes.', 'Chassis codes across thirty-six years'),
          ('The Long Goodbye.', 'Falling sales, and the final car'),
          ('The Whole Story.', 'Records, rivals, and cross-generation stumpers')],
   quiz=dict(top='Q53  &middot;  PART 6  &middot;  THE DEVICE',
             q='What was the full scope of Toyota Team Europe&rsquo;s 1995 penalty?',
             opts=['A fine only, with no suspension', 'Exclusion from 1995, plus a twelve-month suspension', 'A one-rally ban', 'Permanent expulsion from the WRC'], correct=1,
             reveal=("Exclusion from 1995, plus a twelve-month suspension &mdash; the team lost its entire 1995 "
                     "points total, then sat out all of 1996 too, the harshest penalty of the whole scandal.")),
   also=[('supra', 'Toyota Supra Trivia', 'supra/supra-ebook-cover.jpg'),
         ('ae86', 'AE86 Trivia', 'ae86/ae86-ebook-cover.jpg'),
         ('wrx', 'Subaru WRX Trivia', 'wrx/wrx-ebook-cover.jpg'),
         ('rx7', 'RX-7 Trivia', 'rx7/rx7-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 'prelude': dict(
   title_raw='Prelude Trivia & Fun Facts', short='Prelude Trivia', book='prelude', aplus='prelude/v2',
   pitch=("In 1987, a two-door coupe did something no production car had ever done before: it steered from "
          "all four wheels. No computer, no electric motor &mdash; just a mechanical system reacting to how "
          "far and how fast the driver turned the wheel. It stayed in production for twenty-three years "
          "before Honda quietly let it go in 2001, then brought the name back in 2026 as a manual-free hybrid "
          "that shares nothing mechanical with the original. Ninety verified questions across ten parts "
          "&mdash; the name Toyota trademarked first, the VTEC timeline most retellings get wrong, and the "
          "torque-vectoring trick almost nobody remembers."),
   parts=[('An Opening Movement.', 'Origins and the first generation, 1978'),
          ('The Wedge.', 'Second generation and pop-up headlights, 1983'),
          ('Steering History.', 'The world\u2019s first four-wheel steering, 1987'),
          ('VTEC, At Last.', 'The fourth generation, 1991 to 1996'),
          ('The Torque Trick.', 'ATTS and the fifth generation, 1996 to 2001'),
          ('Setting the VTEC Record Straight.', 'Where VTEC really debuted, 1989'),
          ('The Race It Never Ran.', 'Motorsport myths, and the JTCC reality'),
          ('The Quiet End.', 'Sales, discontinuation, and a 25-year gap'),
          ('Back for 2026.', 'The sixth generation\u2019s hybrid return'),
          ('The Whole Story.', 'Cross-generation stumpers')],
   quiz=dict(top='Q19  &middot;  PART 3  &middot;  STEERING HISTORY',
             q='What world first did the third-generation Prelude achieve in 1987?',
             opts=['First production car with anti-lock brakes', 'First mass-production car with four-wheel steering', 'First production car with a turbocharger', 'First production hybrid'], correct=1,
             reveal=("First mass-production car with four-wheel steering &mdash; Honda&rsquo;s own heritage "
                     "materials call it the first steering-angle-sensing four-wheel-steering system on a "
                     "production car, full stop.")),
   also=[('nsx', 'NSX Trivia', 'nsx/nsx-ebook-cover.jpg'),
         ('civic', 'Civic Type R Trivia', 'civic-type-r/civic-type-r-ebook-cover.jpg'),
         ('s2000', 'S2000 Trivia', 's2000/s2000-ebook-cover.jpg'),
         ('rx7', 'RX-7 Trivia', 'rx7/rx7-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 '3000gt': dict(
   title_raw='3000GT Trivia & Fun Facts', short='3000GT Trivia', book='3000gt', aplus='3000gt/v2',
   pitch=("In Japan it was the GTO, a name borrowed from an Italian racing legend. In North America it was the "
          "3000GT, and also the Stealth. It steered with all four wheels, had spoilers that moved by themselves "
          "and a twin-turbo V6, just as Japan&rsquo;s economy began to soften. Then the money ran out and the "
          "gadgets were dropped one by one. Ninety verified questions across ten parts &mdash; the pace car that "
          "lost its job, the lightweight version that beat a Skyline, and a folding hardtop nobody had "
          "marketed since 1959."),
   parts=[('A Name With a History.', 'From a racing term to a Tokyo show car, 1969 to 1990'),
          ('Under the Skin.', 'A saloon platform, a V6 and two turbochargers'),
          ('The Gadgets.', 'Four-wheel steering, active aero, a tunable exhaust'),
          ('The Twin Called Stealth.', 'The American version, a pace car and a Viper'),
          ('On the Road.', 'Stopwatch figures, an NSX showdown, a few complaints'),
          ('The Facelift.', 'The second series, 1994 to 1996'),
          ('The Folding Roof.', 'The Spyder and its retractable hardtop'),
          ('Japan Only.', 'The GTO MR, a footballer\u2019s edition, the price of being big'),
          ('The Last Years.', 'The third series, 1997 to 2000'),
          ('Relatives and Rivals.', 'The Starion, the Eclipse and the Illinois plant')],
   quiz=dict(top='Q20  &middot;  PART 3  &middot;  THE GADGETS',
             q='What drag coefficient did the first-series body achieve with its active aerodynamics?',
             opts=['0.23', '0.28', '0.33', '0.38'], correct=2,
             reveal=("0.33. The active aero control system, with pop-up headlights and moving spoilers, "
                     "enhanced the &ldquo;coke bottle&rdquo; silhouette.")),
   also=[('nsx', 'NSX Trivia', 'nsx/nsx-ebook-cover.jpg'),
         ('300zx', '300ZX Trivia', 'z32/z32-ebook-cover.jpg'),
         ('supra', 'Toyota Supra Trivia', 'supra/supra-ebook-cover.jpg'),
         ('rx7', 'RX-7 Trivia', 'rx7/rx7-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 'gr86': dict(
   title_raw='86 & BRZ Trivia & Fun Facts', short='86 & BRZ Trivia', book='gr86', aplus='gr86/v2',
   pitch=("One company wanted a small, light, rear-drive sports car. Another had a flat-four engine and no "
          "appetite for building one alone. They said no to each other once, the project stopped for six "
          "months, and then they tried again. The result was sold under five names, at least two badges and "
          "a lot of colour options. Ninety verified questions across ten parts &mdash; why the engine is 86 "
          "millimetres wide in two directions, how the twins were told apart, and the second generation "
          "that came in yellow, green and orange."),
   parts=[('Eight Six.', 'A name from 1983 and a monkey-coloured concept'),
          ('The Boxer.', 'A flat-four with direct injection'),
          ('Low and Light.', 'Weight balance, an aluminium bonnet, the tyres'),
          ('Launch Day.', 'Tokyo, a plant in Gunma, a car with five names'),
          ('Twins.', 'The BRZ, the 86 and what told them apart'),
          ('Limited Runs.', 'Yellow, blue and Japan-only editions, 2013 to 2018'),
          ('The Trophy Shelf.', 'The awards of 2012 and 2013'),
          ('The Second Act.', 'The 2021 generation and a bigger flat-four'),
          ('Special Editions of the 2020s.', 'Orange, yellow, green and eight battlecruisers'),
          ('On the Track.', 'Super GT, drifting and a one-make series')],
   quiz=dict(top='Q13  &middot;  PART 2  &middot;  THE BOXER',
             q='What were the bore and stroke of the engine?',
             opts=['79 mm by 91 mm', '86 mm by 86 mm', '92 mm by 75 mm', '94 mm by 86 mm'], correct=1,
             reveal=("86 mm by 86 mm. That gave 1,998 cc, and the 86 mm figure was one of many references "
                     "to the number hidden in the car.")),
   also=[('ae86', 'AE86 Trivia', 'ae86/ae86-ebook-cover.jpg'),
         ('supra', 'Toyota Supra Trivia', 'supra/supra-ebook-cover.jpg'),
         ('wrx', 'Subaru WRX Trivia', 'wrx/wrx-ebook-cover.jpg'),
         ('miata', 'Mazda MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release \u00b7 paperback and Kindle, worldwide from Amazon')),
 'mr2': dict(
   title_raw='MR2 Trivia & Fun Facts', short='MR2 Trivia', book='mr2', aplus='mr2/v2',
   pitch=("It began as a project for a car that was fun to drive and cheap to run, and not necessarily a "
          "sports car. It ended in 2007, after three generations: a light coupe with the engine behind the "
          "seats, a rounder turbocharged car with a reputation for biting, and a small roadster that weighed "
          "under a ton. Ninety verified questions across ten parts &mdash; a supercharger on a clutch, a "
          "suspension fix after snap-oversteer reports, a 211 mph record and an oil habit the facelift did "
          "not cure."),
   parts=[('A Run-About with a Plan.', 'From a design project to the Tokyo show, 1976 to 1984'),
          ('The First Generation.', 'The W10, borrowed engine and all'),
          ('The Supercharger.', 'The 4A-GZE, the T-bar roof and the facelift'),
          ('The Mid-Engine Club.', 'Rivals, awards and a rally car that never raced'),
          ('A Bigger, Rounder Car.', 'The second generation, 1989 to 1993'),
          ('Two Litres and a Turbo.', 'The 3S-GTE on the road and the track'),
          ('The Snap-Oversteer Years.', 'What changed in 1992, and what five revisions did'),
          ('Specials, Records and a V8.', 'Tuning kits, a convertible and a 211 mph run'),
          ('The Roadster.', 'The third generation, 1997 to 2007'),
          ('The End and the Next One.', 'Farewell editions and what came after')],
   quiz=dict(top='Q20  &middot;  PART 3  &middot;  THE SUPERCHARGER',
             q='What made sure the supercharger was driven only when it was needed?',
             opts=['An electromagnetic clutch', 'A vacuum-operated valve', 'A wastegate', 'A thermostat'], correct=0,
             reveal=("An electromagnetic clutch. A belt drove the supercharger, but the clutch engaged it only "
                     "when needed, which helped fuel economy.")),
   also=[('celica', 'Celica Trivia', 'celica/celica-ebook-cover.jpg'),
         ('ae86', 'AE86 Trivia', 'ae86/ae86-ebook-cover.jpg'),
         ('supra', 'Toyota Supra Trivia', 'supra/supra-ebook-cover.jpg'),
         ('nsx', 'NSX Trivia', 'nsx/nsx-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon')),
 'integra': dict(
   title_raw='Integra Trivia & Fun Facts', short='Integra Trivia', book='integra', aplus='integra/v2',
   pitch=("It began as the sportier cousin of a small hatchback called the Quint. Four years later it carried "
          "the first variable-valve engine its maker ever built. In 1995 it got a Type R that magazines "
          "called the best front-wheel-drive car ever made. In 2006 it was cancelled, and sixteen years later "
          "it came back. Ninety verified questions across ten parts &mdash; the spider eyes, the "
          "hand-polished ports, the car thieves who liked it and the touring-car titles it won."),
   parts=[("The Quint's Successor.", 'A liftback with a twin-cam engine, 1985 to 1989'),
          ('The Cam Lobes.', 'The first engine with a second set of cam lobes'),
          ('The Hardtop and the GS-R.', 'A new four-door body, 1989 to 1993'),
          ('Spider Eyes.', 'Four headlights, a second chance, 1993 to 2001'),
          ('Trim Letters.', 'RS, LS, SE, GS, GS-R and a car thieves liked'),
          ('The Type R.', 'A hand-built engine and 8,600 rpm'),
          ('Spec R.', 'Revisions, stopwatches and the magazines'),
          ('A New Name.', 'A new engine family, a last 450 cars'),
          ('Racing and Trophies.', 'Touring-car titles and a safety car'),
          ('The Comeback.', 'A name back after sixteen years, 2021 to 2026')],
   quiz=dict(top='Q20  &middot;  PART 3  &middot;  THE HARDTOP AND THE GS-R',
             q='What made the saloon look like a hardtop?',
             opts=['It had no B-pillar', 'It had a very low roof', 'It had no rear doors', 'Its doors had no window frames'], correct=3,
             reveal=("Its doors had no window frames. It was only styled as a hardtop and kept the B-pillar.")),
   also=[('prelude', 'Prelude Trivia', 'prelude/prelude-ebook-cover.jpg'),
         ('nsx', 'NSX Trivia', 'nsx/nsx-ebook-cover.jpg'),
         ('civic', 'Civic Type R Trivia', 'civic-type-r/civic-type-r-ebook-cover.jpg'),
         ('s2000', 'S2000 Trivia', 's2000/s2000-ebook-cover.jpg')],
   when='Coming soon',
   soon_line=('Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon')),
 'camaro': dict(**{'title_raw': 'Camaro Trivia & Fun Facts', 'short': 'Camaro Trivia', 'book': 'camaro', 'aplus': 'camaro/v2', 'pitch': 'It was announced to journalists by a society for getting rid of panthers, and its name came, so the story goes, out of an old French and English dictionary. Ninety verified questions across ten parts &mdash; RS, SS and the code called Z/28, the all-aluminium 427, the IROC-Z years, the comeback and the last cars of 2023.', 'parts': [('The Society Against Panthers.', 'Telegrams and a secret codename, 1965–1966'), ('RS, SS and a Code Called Z/28.', 'The first model year, 1967'), ('Penske, COPO and the All-Aluminium 427.', 'Racing and back-door orders, 1968–1969'), ('Longer, Lower and Nearly Cancelled.', 'Strikes, fuel crisis and a record sales year, 1970–1981'), ('Hatchbacks and the IROC-Z.', 'Fuel injection and a racing name, 1982–1992'), ('Plastic Panels and Aluminium V8s.', 'The Canadian-built generation and its farewell, 1993–2002'), ('Back from the Dead.', 'A concept car comes to life, 2006–2015'), ('The Sixth and Last.', 'Lighter, faster and then gone, 2016–2024'), ('Racing on Three Continents.', 'Trans-Am, Australia, Daytona and a stock car at Le Mans'), ('Pace Cars, Film Stars and Special Editions.', 'The Camaro at the front of the field and on the screen')], 'quiz': {'top': 'Q1  &middot;  PART 1  &middot;  THE SOCIETY AGAINST PANTHERS', 'q': 'What codename did the press use for Chevrolet&rsquo;s Mustang rival before it was announced?', 'opts': ['Panther', 'Cougar', 'Puma', 'Wildcat'], 'correct': 0, 'reveal': 'Panther &mdash; reports about it ran before the launch.'}, 'also': [('supra', 'Toyota Supra Trivia', 'supra/supra-ebook-cover.jpg'), ('350z', '350Z Trivia', '350z/350z-ebook-cover.jpg'), ('miata', 'MX-5 Miata Trivia', 'miata/miata-ebook-cover.jpg'), ('s2000', 'S2000 Trivia', 's2000/s2000-ebook-cover.jpg')], 'when': 'Coming soon', 'soon_line': 'Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon'}),
 '350z': dict(**{'title_raw': '350Z Trivia & Fun Facts', 'short': '350Z Trivia', 'book': '350z', 'aplus': '350z/v2', 'pitch': 'For several years there was no new Z to buy. Then came an orange concept built in a hurry, a promise from the man hired to rescue the company, and a two-seater with a 3.5-litre V6. Ninety verified questions across ten parts &mdash; the original it had to live up to, the HR engine, the Nismo editions, racing, drifting and films.', 'parts': [('The Gap and the Comeback.', 'How the Z returned, 1996–2001'), ('The Car It Had to Live Up To.', 'The first Z, from 1969'), ('Shape and Skeleton.', 'Design studio and platform'), ('Three and a Half Litres.', 'The VQ35DE engine'), ('On Sale.', 'Trims, prices and the open car, 2002–2005'), ('Facelift and High Revs.', '2006–2008'), ('Limited and Sharpened.', 'Anniversary cars and Nismo versions'), ('On the Circuit.', 'Super GT and club racing'), ('Sideways and On Screen.', 'Drifting, speed trials, films and games'), ('Verdicts and Successors.', 'Awards, criticism and what came next')], 'quiz': {'top': 'Q4  &middot;  PART 1  &middot;  THE GAP AND THE COMEBACK', 'q': 'How many cylinders did the 1999 concept&rsquo;s engine have?', 'opts': ['Four', 'Six', 'Eight', 'Three'], 'correct': 0, 'reveal': 'Four &mdash; a 2.4-litre unit, not the six that Z fans expected.'}, 'also': [('z32', '300ZX Trivia', 'z32/z32-ebook-cover.jpg'), ('camaro', 'Camaro Trivia', 'camaro/camaro-ebook-cover.jpg'), ('skyline', 'Skyline GT-R Trivia', 'skyline/skyline-ebook-cover.jpg'), ('supra', 'Toyota Supra Trivia', 'supra/supra-ebook-cover.jpg')], 'when': 'Coming soon', 'soon_line': 'Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon'}),
 '944': dict(**{'title_raw': 'Porsche 944 Trivia & Fun Facts', 'short': '944 Trivia', 'book': '944', 'aplus': '944/v2', 'pitch': 'Its engine was, in essence, half of a V8. The design it grew from was first ordered by Volkswagen and then handed back, and the new four was tried out at Le Mans before it reached a showroom. Ninety verified questions across ten parts &mdash; the 924, the balance shafts, the Turbo, the sixteen-valve cars, cabriolets, Cup racing and the 968.', 'parts': [('The Car That Was Handed Back.', 'A joint project, a cancellation and a buy-back, 1972–1975'), ('Water in the Radiator.', 'The 924, the car the 944 grew out of, 1976–1980'), ('Rehearsal at Le Mans.', 'Carrera GT and the prototype with a new engine, 1980–1981'), ('Half of a V8.', 'The engine that made the 944'), ('The Road Car.', 'Wide arches and even balance, 1982–1989'), ('Boost.', 'The 944 Turbo and the Turbo S, 1986–1991'), ('Sixteen Valves.', 'The 944 S and S2'), ('Roofs Off and Rarities.', 'Cabriolets, a tuner&rsquo;s turbo and short runs'), ('On the Track.', 'Cup racing, club racing and the long afterlife'), ('The Last of the Line.', 'The 968, 1992–1995')], 'quiz': {'top': 'Q29  &middot;  PART 4  &middot;  HALF OF A V8', 'q': 'The 944 engine was in essence half of which other Porsche engine?', 'opts': ['The 928&rsquo;s V8', 'The 911&rsquo;s flat six', 'The 917&rsquo;s flat twelve', 'The 914&rsquo;s flat four'], 'correct': 0, 'reveal': 'The V8 of the 928 &mdash; though very few parts were actually interchangeable.'}, 'also': [('boxster', 'Boxster Trivia', 'boxster/final/boxster-ebook-cover.jpg'), ('e30', 'BMW E30 Trivia', 'e30/final/e30-ebook-cover.jpg'), ('z3', 'BMW Z3 Trivia', 'z3/final/z3-ebook-cover.jpg'), ('etype', 'E-Type Trivia', 'etype/final/etype-ebook-cover.jpg')], 'allow': ['Volkswagen'], 'when': 'Coming soon', 'soon_line': 'Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon'}),
 'bronco': dict(**{'title_raw': 'Bronco Trivia & Fun Facts', 'short': 'Bronco Trivia', 'book': 'bronco', 'aplus': 'bronco/v2', 'pitch': 'It began as a short, square off-roader meant to take on the Jeep. It raced in the Mexican desert, grew to the size of a pickup and came back after a quarter of a century with doors that lift off. Ninety verified questions across ten parts &mdash; the clay models, the Baja Broncos, Project Shorthorn, the four-door conversions, the cars that never were and the return.', 'parts': [('A New Kind of Horse.', 'From clay models to the showroom, 1963–1965'), ('Flat Glass and Straight Bumpers.', 'The shape and the first engines, 1966'), ('Sport, Ranger and Long Options.', 'Parts, trims and changes, 1966–1977'), ('Dust of Baja.', 'Stroppe, Holman-Moody and the long desert races'), ('Project Shorthorn.', 'The Bronco grows up, 1973–1979'), ('Lighter, Then Stronger.', 'The third generation, 1980–1986'), ('The Last Full-Size Years.', 'Fourth and fifth generations, 1987–1996'), ('Four Doors and a Freeway.', 'The Centurion conversions'), ('Broncos That Never Were.', 'Show cars, prototypes and cancelled returns'), ('The Return.', 'After a quarter of a century, 2020 onwards')], 'quiz': {'top': 'Q64  &middot;  PART 8  &middot;  FOUR DOORS AND A FREEWAY', 'q': 'What was the four-door aftermarket full-size Bronco called?', 'opts': ['Regency Brave', 'Stroppe Wagon', 'Prairie Master', 'Centurion Classic'], 'correct': 3, 'reveal': 'The Centurion Classic &mdash; offered until the end of Bronco production in 1996.'}, 'also': [('wrangler', 'Jeep Wrangler Trivia', 'wrangler/final/wrangler-ebook-cover.jpg'), ('4runner', '4Runner Trivia', '4runner/final/4runner-ebook-cover.jpg'), ('f150', 'F-150 Trivia', 'f150/final/f150-ebook-cover.jpg'), ('landcruiser', 'Land Cruiser Trivia', 'landcruiser/final/landcruiser-ebook-cover.jpg')], 'when': 'Coming soon', 'soon_line': 'Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon'}),
}


def datauri(path, width, quality):
    im = Image.open(path).convert('RGB')
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=quality, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def build(slug):
    cfg = BOOKS[slug]
    title = cfg['title_raw'].replace('&', '&amp;')
    s = SRC.read_text()
    dv = re.search(rf"/video/{DONOR['slug']}-promo-(\d+)\.mp4", s)
    donor_ver = dv.group(1) if dv else None      # 15.12 у донора ролик «листаем книгу», ставится потом publish_book_video.py

    # 1. картинки: герой 640 + четыре соседа 300
    blobs = list(re.finditer(r'data:image/jpeg;base64,[A-Za-z0-9+/=]+', s))
    assert len(blobs) == 5, len(blobs)
    new_blobs = [datauri(KDP / cfg['book'] / f"{cfg['book']}-ebook-cover.jpg", 640, 82)]
    new_blobs += [datauri(KDP / p, 300, 80) for _, _, p in cfg['also']]
    for m, nb in zip(reversed(blobs), reversed(new_blobs)):
        s = s[:m.start()] + nb + s[m.end():]

    # 2. ролик: вертикальный мастер, версионное имя по размеру, постер с финальным кадром
    mp4 = KDP / 'video' / 'out' / f"{cfg['book']}-quiz-vertical.mp4"
    if not mp4.exists() or not donor_ver:
        # Ролика ещё нет (будет после выхода книги): секцию трейлера убираем, чтобы не показывать видео донора.
        tr = re.search(r'<section id="trailer">.*?</section>\n\n', s, re.S)
        assert tr, 'секция трейлера донора не найдена'
        s = s[:tr.start()] + s[tr.end():]
        vname = '(нет ролика)'
    else:
        w, h = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                               'stream=width,height', '-of', 'csv=p=0', str(mp4)],
                              capture_output=True, text=True).stdout.strip().split(',')[:2]
        assert int(h) > int(w), f'мастер не вертикальный: {w}x{h}'
        vdir = DEPLOY / 'video'
        ver = mp4.stat().st_size
        vname, pname = f'{slug}-promo-{ver}.mp4', f'{slug}-promo-{ver}-poster.jpg'
        shutil.copy(mp4, vdir / vname)
        shutil.copy(mp4, vdir / f'{slug}-promo.mp4')
        subprocess.run(['ffmpeg', '-y', '-ss', '23.6', '-i', str(mp4), '-frames:v', '1', '-q:v', '4',
                        str(vdir / pname), '-loglevel', 'error'], check=True)
        for old, new in ((f"/video/{DONOR['slug']}-promo-{donor_ver}-poster.jpg", f'/video/{pname}'),
                         (f"/video/{DONOR['slug']}-promo-{donor_ver}.mp4", f'/video/{vname}')):
            assert old in s, old
            s = s.replace(old, new)

    # 3. A+ модули 1, 5, 6
    apd = DEPLOY / 'aplus' / slug
    apd.mkdir(parents=True, exist_ok=True)
    for n, key, wmax in [(1, 'hero', 970), (5, 'gift', 700), (6, 'author', 700)]:
        im = Image.open(Path('/Users/jexxx/kdp/tools/aplus-batch/out') / cfg['aplus'] / f'module{n}_{key}.png').convert('RGB')
        if im.width > wmax:
            im = im.resize((wmax, round(im.height * wmax / im.width)), Image.LANCZOS)
        im.save(apd / f'{n}.jpg', 'JPEG', quality=82, optimize=True, progressive=True)
    s = s.replace(f"/aplus/{DONOR['slug']}/", f'/aplus/{slug}/')

    # 4. «What's inside»
    old_parts = re.search(r'<div class="parts">.*?</div></div>\n  </div>\n</section>', s, re.S).group(0)
    rows = '\n'.join(
        f'<div class="part"><span class="num">{i:02d}</span><span><span class="pt">{t}</span> '
        f'<span class="ps">{sub}</span></span></div>'
        for i, (t, sub) in enumerate(cfg['parts'], 1))
    s = s.replace(old_parts, f'<div class="parts">{rows}</div>\n  </div>\n</section>')

    # 5. пробный вопрос: ссылка ведёт на саму страницу, потому что книги ещё нет в продаже
    q = cfg['quiz']
    old_try = re.search(r'<div class="qtop">.*?</div>\n      </div>\n    </div>', s, re.S).group(0)
    opts = '\n'.join(f'<button class="opt"><span class="tag">{"ABCD"[i]}</span><span>{o}</span></button>'
                     for i, o in enumerate(q['opts']))
    new_try = f'''<div class="qtop">{q['top']}</div>
      <div class="qbody">
        <div class="q">{q['q']}</div>
        <div class="opts" id="opts">{opts}</div>
        <div class="stamp" id="stamp"></div>
        <div class="reveal" id="reveal">{q['reveal']}<br><b>There are 89 more where that came from.</b> {cfg['when']} on Amazon — or <a href="/#quiz">take the full entrance exam &rarr;</a></div>
      </div>
    </div>'''
    s = s.replace(old_try, new_try)
    assert 'const CORRECT = ' in s
    s = re.sub(r'const CORRECT = \d+;[^\n]*', f"const CORRECT = {q['correct']};", s, count=1)

    # 6. тексты и ссылки
    s = s.replace(f"/books/{DONOR['slug']}/", f'/books/{slug}/')
    s = s.replace(f"/covers/{DONOR['slug']}.jpg", f'/covers/{slug}.jpg')
    assert DONOR['pitch'] in s
    s = s.replace(DONOR['pitch'], cfg['pitch'])
    cut = re.search(r'content="(Nobody at Volkswagen asked[^"]*)"', s)
    assert cut, 'обрезанный питч не найден'
    s = s.replace(cut.group(1), cfg['pitch'][:len(cut.group(1))].rsplit(' ', 1)[0])
    ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    s = s[:ld.start(1)] + ld.group(1).replace(f'"{DONOR["title_raw"]}', f'"{cfg["title_raw"]}') + s[ld.end(1):]
    s = s.replace(DONOR['title_raw'].replace('&', '&amp;'), title)
    s = s.replace(DONOR['title_raw'], cfg['title_raw'])
    s = s.replace(DONOR['short'], cfg['short'])

    # 6б. «2 sources per fact» — у BMW-книг часть фактов с одним источником (factcheck.json), число не подтверждено
    s = s.replace('<div class="num">2</div><div class="lbl">Sources per fact</div>',
                  '<div class="num">4</div><div class="lbl">Choices per question</div>')

    s = s.replace('Every fact verified against two independent sources.',
                  'Facts checked against reference works and period coverage.')

    # 7. КНОПКИ ПОКУПКИ → блок «скоро». Ссылок на Amazon у книги без ASIN быть не должно.
    buy = re.search(r'<a class="btn primary" href="https://www\.amazon\.com/dp/[A-Z0-9]+"[^>]*>[^<]*</a>\s*'
                    r'<a class="btn ghost" href="https://www\.amazon\.com/dp/[A-Z0-9]+"[^>]*>[^<]*</a>', s)
    assert buy, 'кнопки покупки не найдены'
    s = s[:buy.start()] + (
        f'<span class="btn primary" style="cursor:default">{cfg["when"]} on Amazon</span>\n'
        f'        <span class="btn ghost" style="cursor:default">Paperback &amp; Kindle</span>'
    ) + s[buy.end():]
    # подпись под кнопками говорила так, будто книга уже в продаже
    ship = 'Ships worldwide from Amazon \u00b7 Great as a gift'
    assert ship in s, 'подпись под кнопками не найдена'
    s = s.replace(ship, cfg['soon_line'])
    s = re.sub(r'https://www\.amazon\.com/dp/[A-Z0-9]+', f'https://janwalkerbooks.com/books/{slug}/', s)
    s = s.replace(DONOR['pb'], '').replace(DONOR['kin'], '')

    # 7б. Секция отзывов: у книги без ASIN она строит битую ссылку
    # https://www.amazon.com/dp/#customerReviews, да и отзывов быть ещё не может.
    rv = re.search(r'<section[^>]*id="review".*?</section>', s, re.S)
    assert rv, 'секция отзывов не найдена'
    s = s[:rv.start()] + s[rv.end():]
    # и её скрипт, который обращается к пустому ASIN
    for anchor in ('rv-main', 'rv-all'):
        assert anchor not in s.split('<script')[0], anchor
    sc = re.search(r'<script>(?:(?!</script>).)*rv-main(?:(?!</script>).)*</script>', s, re.S)
    if sc:
        s = s[:sc.start()] + s[sc.end():]

    s = re.sub(r'<!--personal-->.*?<!--/personal-->\n?', '', s, flags=re.S)   # блок Personal Edition донора; свой ставит make_personal_block.py
    # следов донора не осталось нигде, кроме карточек соседей
    old_also = re.search(r'<div class="also">.*?</div></a></div>', s, re.S).group(0)
    cards = '\n'.join(f'<a href="/books/{sl}/"><img src="{nb}" alt="{nm} cover"><div class="t">{nm}</div></a>'
                      for (sl, nm, _), nb in zip(cfg['also'], new_blobs[1:]))
    s = s.replace(old_also, f'<div class="also">{cards}</div>')
    probe = re.sub(r'<div class="also">.*?</div>\n  </div>', '', s, flags=re.S)
    probe = re.sub(r'data:image/\w+;base64,[A-Za-z0-9+/=]+', '', probe)
    for t in cfg.get('allow', []):
        probe = probe.replace(t, '')
    leftovers = re.findall(DONOR['leftovers'], probe)
    assert not leftovers, f'остались следы донора: {set(leftovers)}'
    assert 'amazon.com/dp/' not in s, 'осталась ссылка на несуществующий товар'
    json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S).group(1))

    out = DEPLOY / 'books' / slug
    out.mkdir(parents=True, exist_ok=True)
    (out / 'index.html').write_text(s)
    cov = Image.open(KDP / cfg['book'] / f"{cfg['book']}-ebook-cover.jpg").convert('RGB')
    cov = cov.resize((1000, round(cov.height * 1000 / cov.width)), Image.LANCZOS)
    cov.save(DEPLOY / 'covers' / f'{slug}.jpg', 'JPEG', quality=85, optimize=True)
    print(f'books/{slug}/index.html  {len(s)/1e3:.0f} KB  ·  video {vname}  ·  aplus '
          + ', '.join(sorted(p.name for p in apd.iterdir())))


BOOKS['niva'] = {'title_raw': 'Lada Niva Trivia & Fun Facts', 'short': 'Lada Niva Trivia', 'book': 'niva', 'aplus': 'niva/v2', 'pitch': 'A premier asked for a car for the village. The first prototypes earned an animal for a nickname, and the car that followed went to the Paris-Dakar, to the North Pole and into a circus with a bear at the wheel. Ninety verified questions across ten parts &mdash; the Crocodile, four wheels driven all the time, the many export names and a very long production life.', 'parts': [('A Car for the Village.', 'A premier asks for a car, 1970'), ('The Crocodile.', 'Prototypes and punishment'), ('Four Wheels, All the Time.', 'The engineering inside'), ('On the Line.', 'From the first car to the millions'), ('One Car, Many Names.', 'Taiga, Cossack, Bushman'), ('The Niva Goes Abroad.', 'A farmer&rsquo;s car in fashion'), ('Sand in the Gearbox.', 'The Paris-Dakar and beyond'), ('To the Ends of the Earth.', 'Ice, altitude and water'), ('Strange Relations.', 'Boats, pickups and a bear'), ('Would Not Retire.', 'Small changes, a very long life')], 'quiz': {'top': 'Q10  &middot;  PART 2  &middot;  THE CROCODILE', 'q': 'Which animal gave the first prototype its nickname?', 'opts': ['The bear', 'The camel', 'The hedgehog', 'The crocodile'], 'correct': 3, 'reveal': 'The crocodile &mdash; the name came from the shape of its blunt nose. The car was then drawn again, with a steel roof.'}, 'also': [('landcruiser', 'Land Cruiser Trivia', 'landcruiser/final/landcruiser-ebook-cover.jpg'), ('gwagon', 'G-Wagon Trivia', 'gwagon/gwagon-ebook-cover.jpg'), ('wrangler', 'Jeep Wrangler Trivia', 'wrangler/wrangler-ebook-cover.jpg'), ('bronco', 'Bronco Trivia', 'bronco/final/bronco-ebook-cover.jpg')], 'when': 'Coming soon', 'soon_line': 'Printed and proofread, in the last checks before release · paperback and Kindle, worldwide from Amazon'}

if __name__ == '__main__':
    for a in sys.argv[1:]:
        build(a)
