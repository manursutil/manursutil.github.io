#!/usr/bin/env python3
"""Genera las páginas HTML a partir de content.py. Uso: python3 src/build.py [carpeta]"""
import re, sys
from pathlib import Path
sys.dont_write_bytecode = True
from content import HOME, P, UI

SITE = 'https://manursutil.github.io/'
FILES = dict(  # página: (español, inglés)
    home=('index', 'index'), projects=('proyectos', 'projects'), deploykit=('deploykit',) * 2, pulso=('pulso-lanzarote',) * 2,
    aquarium=('aquarium',) * 2, snake=('snake-ai',) * 2, portside=('portside',) * 2, about=('sobre-mi', 'about'),
    exp=('experiencia', 'experience'), skills=('habilidades', 'skills'), contact=('contacto', 'contact'))
ART = dict(computer=(210, 196), window=(182, 210), cabinet=(112, 200), books=(208, 144), letter=(195, 130), portrait=(196, 202))
NAV = (('home', 'lab', 'desk', 42), ('projects', 'projects', 'computer-s', 54), ('about', 'about', 'portrait', 54),
       ('exp', 'exp', 'cabinet-s', 54), ('skills', 'skills', 'books-s', 38), ('contact', 'contact', 'letter-s', 36))
DESC = dict(es='Portfolio de Manuel Rodríguez Sutil, ingeniero de software y estudiante de Ciencia de Datos en Lanzarote.',
            en='Portfolio of Manuel Rodríguez Sutil, software engineer and Data Science student in Lanzarote.')
# Quien entra en la portada con el navegador en otro idioma, y no ha elegido español, va a la versión inglesa.
DETECT = '''<script>try{const l=localStorage.getItem("portfolio-language")||(navigator.languages?.[0]||navigator.language||"en").toLowerCase();if(!l.startsWith("es"))location.replace("en/")}catch{}</script>\n'''


def path(page, lang):
    return ('en/' if lang == 'en' else '') + FILES[page][lang == 'en'] + '.html'


def url(page, lang):
    return SITE + re.sub(r'index\.html$', '', path(page, lang))


def row(r):
    note = f'<div class="n">{r[1]}</div>' if r[1] else ''
    return f'<div class="row"><div>{r[0]}</div>{note}</div>'


def switch(page, lang):
    def item(l, name):
        if l == lang:
            return f'<b lang="{l}" aria-current="true">{name}</b>'
        return f'<a lang="{l}" hreflang="{l}" data-lang="{l}" href="[[{l}:{page}]]">{name}</a>'
    return f'<nav class="lang" aria-label="{UI[lang]["lang"]}">{item("es", "Español")}{item("en", "English")}</nav>'


def nav(page, lang):
    u = UI[lang]
    current = 'projects' if 'next' in P[page] else page
    links = ''
    for key, label, img, height in NAV:
        on = f' class="on" aria-current="{"page" if key == page else "true"}"' if key == current else ''
        links += f'<a{on} href="[[{key}]]"><img src="@@{img}@@" alt="" style="height:{height}px"><span>{u[label]}</span></a>\n'
    return f'<nav class="nav" aria-label="{u["nav"]}">\n{links}</nav>'


def home(lang):
    h, u = HOME[lang], UI[lang]
    alt = h['alts']

    def link(page, x, y, img, w, hh, alt, label, cls='', img_cls=''):
        return f'<a{cls} href="[[{page}]]" style="left:{x}px;top:{y}px"><img{img_cls} src="@@{img}@@" width="{w}" height="{hh}" alt="{alt}"><span>{label}</span></a>\n'

    def deco(x, y, img, w, hh):
        return f'<img class="deco" src="@@{img}@@" width="{w}" height="{hh}" alt="" style="left:{x}px;top:{y}px">\n'

    scene = (link('pulso', 0, 10, 'window', 260, 300, alt[0], 'Pulso Lanzarote')
             + link('about', 350, 4, 'portrait', 204, 199, alt[1], u['about'], img_cls=' class="fr"')
             + deco(656, 14, 'clock', 128, 128) + deco(130, 408, 'desk', 680, 300)
             + link('skills', 290, 290, 'books', 195, 135, alt[2], u['skills'])
             + link('projects', 540, 186, 'computer', 270, 252, alt[3], u['projects'])
             + link('contact', 412, 492, 'letter', 120, 80, alt[4], u['contact']) + deco(876, 204, 'cactus', 120, 180)
             + link('exp', 852, 378, 'cabinet', 168, 300, alt[5], u['exp'], cls=' class="cab"'))
    return f'''<header class="hd">{switch('home', lang)}<h1>Manuel Rodríguez Sutil</h1><p class="m line">{h['line']}</p></header>
<main>
<div class="scene">
{scene}</div>
<div class="paper" id="sitio">
{chr(10).join(map(row, h['rows']))}
<hr><div class="foot"><p>{h['place']}</p><p hidden>{u['updated']}</p></div></div>
</main>'''


def inner(page, lang):
    p, u = P[page], UI[lang]
    c = p[lang]
    rows = c['rows']
    if page == 'projects':
        rows = [(re.sub(r'</p>$', f'<sup>({i})</sup></p>', body), f'<b>({i})</b> {note}') for i, (body, note) in enumerate(rows, 1)]
    head = f'<h1>{c["t"]}</h1><p class="sub">{c["s"]}</p>'
    if 'next' in p:
        head = f'<p class="crumb"><a href="[[projects]]">{u["projects"]}</a> / {c["t"]}</p>' + head
    if 'art' in p:
        w, h = ART[p['art']]
        head = f'<div class="t"><div>{head}</div><img src="@@{p["art"]}@@" width="{w}" height="{h}" alt=""></div>'
    back = f'<p><a href="[[home]]">{u["back"]}</a></p>'
    if 'next' in p:
        key, name = p['next']
        foot = f'<p>{u["next"]}: <a href="[[{key}]]">{name}</a></p>{back}'
    else:
        foot = f'{back}<p hidden>{u["updated"]}</p>'
    html = f'{switch(page, lang)}\n{nav(page, lang)}\n<main class="paper">\n{head}<hr>\n' + '\n'.join(map(row, rows)) + f'\n<hr><div class="foot">{foot}</div>\n</main>'
    return html.replace('<table>', '<table class="num">') if page == 'aquarium' else html


def document(page, lang):
    root = '../' if lang == 'en' else ''
    title = 'Manuel Rodríguez Sutil' if page == 'home' else f'{P[page][lang]["t"]} | Manuel Rodríguez Sutil'
    desc = DESC[lang] if page == 'home' else f'{P[page][lang]["t"]}. {P[page][lang]["s"].rstrip(".")}. Manuel Rodríguez Sutil.'
    body = home(lang) if page == 'home' else inner(page, lang)
    body = re.sub(r'\[\[(?:(es|en):)?(\w+)\]\]', lambda m: root + path(m[2], m[1] or lang), body)
    body = re.sub(r'@@([\w.-]+)@@', lambda m: f'{root}assets/retro/{m[1]}' + ('' if '.' in m[1] else '.png'), body)
    return f'''<!doctype html>
<!-- Generado por src/build.py. Los textos se editan en src/content.py -->
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{DETECT if (page, lang) == ('home', 'es') else ''}<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url(page, lang)}">
<link rel="canonical" href="{url(page, lang)}">
<link rel="alternate" hreflang="es" href="{url(page, 'es')}">
<link rel="alternate" hreflang="en" href="{url(page, 'en')}">
<link rel="icon" href="{root}assets/retro/computer-s.png" type="image/png">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cutive+Mono&amp;family=Tinos:ital,wght@0,400;0,700;1,400;1,700&amp;display=swap">
<link rel="stylesheet" href="{root}style.css">
<script src="{root}script.js" defer></script>
</head>
<body>
<div class="r"><div class="in">
{body}
</div></div>
</body>
</html>
'''


if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent
    (out / 'en').mkdir(parents=True, exist_ok=True)
    for page in FILES:
        for lang in ('es', 'en'):
            (out / path(page, lang)).write_text(document(page, lang), encoding='utf-8')
