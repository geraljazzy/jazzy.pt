#!/usr/bin/env python3
"""Gera kreate-tours.html: uma versão num único ficheiro, com imagens e fontes embutidas.

Uso:  python3 build.py
O site "normal" é o index.html + pastas img/ e fonts/ (mais leve, ideal para alojar).
O ficheiro único serve para enviar por mensagem ou abrir em qualquer lado sem internet.
Leva o filme do topo embutido; os filmes de cada viagem ficam de fora (mostra as fotografias).
"""
import base64
import json
import pathlib
import re

here = pathlib.Path(__file__).parent
html = (here / 'index.html').read_text(encoding='utf-8')
MIME = {'.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2'}


def data_uri(path):
    p = here / path
    return 'data:%s;base64,%s' % (MIME[p.suffix], base64.b64encode(p.read_bytes()).decode())


# fotografias usadas pelo JavaScript
emb = {p.stem: data_uri('img/' + p.name) for p in sorted((here / 'img').glob('*.webp'))}
emb['hero-video'] = 'data:video/mp4;base64,' + base64.b64encode((here / 'img/hero.mp4').read_bytes()).decode()   # filme do hero
assert '/*EMB*/' in html
html = html.replace('const EMB = {};/*EMB*/', 'const EMB = ' + json.dumps(emb) + ';')

# fontes, logótipo e favicon referidos no HTML/CSS
html = re.sub(r'url\((fonts/[\w-]+\.woff2)\)', lambda m: 'url(%s)' % data_uri(m.group(1)), html)
html = re.sub(r'url\((img/[\w-]+\.png)\)', lambda m: 'url(%s)' % data_uri(m.group(1)), html)
html = re.sub(r'(src|href)="(img/[\w-]+\.(?:png|jpg))"', lambda m: '%s="%s"' % (m.group(1), data_uri(m.group(2))), html)

out = here / 'kreate-tours.html'
out.write_text(html, encoding='utf-8')
print('%s: %.1f MB' % (out.name, out.stat().st_size / 1e6))
