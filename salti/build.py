"""Junta as peças de src/ num único index.html.
Correr com:  python3 build.py   (dentro da pasta salti, depois de mexer em qualquer ficheiro de src/)."""
import os, re

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
ORDEM_CSS = ['base/1-cores-e-medidas', 'base/2-fundacao', 'base/3-tipografia', 'base/4-botoes-e-links', 'base/5-animacoes', '01-nav', '02-hero', '03-faixa', '04-manifesto', '05-galeria', '06-promessas', '07-lista', '08-rodape', '99-sem-animacoes']

def ler(nome):
    return open(os.path.join(SRC, nome), encoding='utf-8').read()

def incluir(texto):
    return re.sub(r'[ \t]*<!--#include (\S+?)-->\n?', lambda m: incluir(ler(m.group(1))), texto)

pagina = incluir(ler('pagina.html'))
pagina = pagina.replace('/*#css*/', '\n'.join(ler(n + '.css') for n in ORDEM_CSS))
pagina = pagina.replace('/*#js*/', ler('main.js'))
assert '#include' not in pagina and '/*#' not in pagina
open(os.path.join(os.path.dirname(SRC), 'index.html'), 'w', encoding='utf-8').write(pagina)
print('ok')
