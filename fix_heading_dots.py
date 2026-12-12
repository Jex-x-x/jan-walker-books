#!/usr/bin/env python3
"""Headings without full stops (Ян 12.12.2026): «Tell the next reader.» -> «Tell the next reader»,
«Ten parts. Ninety questions.» -> «Ten parts, ninety questions». Only short h1-h3 titles; question
text and boxed paragraphs (long, or with '?') are left alone. Idempotent: run after any page script.
python3 fix_heading_dots.py [--dry]"""
import glob, html, re, sys

HERE = __file__.rsplit('/', 1)[0]
H = re.compile(r'<(h[1-3])([^>]*)>(.*?)</\1>', re.S)
GAP = r'((?:\s|<br\s*/?>|</?span[^>]*>|</?em>)+)'


def plain(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def fix(inner):
    t = plain(inner)
    if t.endswith('...') or '?' in t or len(t) > 70 or not (t.endswith('.') or re.search(r'\.\s+[A-Z0-9]', t)):
        return inner
    inner = re.sub(r'\.(\s*(?:</[^>]+>\s*)*)$', r'\1', inner)                       # final stop
    return re.sub(r'\.' + GAP + r'([A-Z\u00c0-\u00dd](?![A-Z])|\d)',   # inner stop -> comma
                  lambda m: ',' + m.group(1) + m.group(2).lower(), inner)


def main(dry):
    n = 0
    for f in glob.glob(f'{HERE}/**/*.html', recursive=True):
        s = open(f, encoding='utf-8').read()
        new = H.sub(lambda m: f'<{m.group(1)}{m.group(2)}>{fix(m.group(3))}</{m.group(1)}>', s)
        if new != s:
            n += 1
            if not dry:
                open(f, 'w', encoding='utf-8').write(new)
    print(('would change' if dry else 'changed'), n, 'files')


if __name__ == '__main__':
    assert fix('Ten parts. Ninety questions.') == 'Ten parts, ninety questions'
    assert fix('<span class="row3">arguments.</span>') == '<span class="row3">arguments</span>'
    assert fix('Zehn Teile. Neunzig Fragen.') == 'Zehn Teile, neunzig Fragen'
    assert fix('Which model? What.') == 'Which model? What.'
    assert fix('Premium Editions. A series of its own') == 'Premium Editions, a series of its own'
    assert fix('10 parts. 90 questions.') == '10 parts, 90 questions'
    assert fix('Made by BMW. Not by us.') == 'Made by BMW, not by us'
    main('--dry' in sys.argv)
