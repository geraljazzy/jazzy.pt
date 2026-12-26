#!/usr/bin/env python3
"""Monta os filmes do site a partir de filmagens reais (ver CREDITOS.md).

Uso:  python3 montar.py <pasta-dos-clips> <pasta-img-do-site> [so-hero]
Cada viagem: 3 planos de 4 s, loop perfeito de 12 s (img/v/<id>.mp4, 1280x720)
e 3 fotogramas (img/<id>-1..3.webp).
Topo: 6 planos, loop de 24 s, em dois cortes: img/hero.mp4 (1920x1080, computador)
e img/hero-m.mp4 (1080x1920, telemóvel, enquadrado plano a plano).
Todos os planos levam um avanço lento de câmara e um acerto de cor comum.
Precisa de ffmpeg e Pillow.
"""
import pathlib
import subprocess
import sys

from PIL import Image

CLIPS, IMG = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
SEG, FADE, PUSH = 4.5, 0.5, 0.05
GRADE = 'eq=contrast=1.06:saturation=1.15,unsharp=5:5:0.45:5:5:0'

# viagem: [(clip, segundo de início)]
TRIPS = {
    'tailandia': [(7060, 2), (11302, 1), (11046, 1)],
    'maldivas': [(2890, .3), (2883, 1), (1577, 2)],
    'japao': [(4403, 1), (30148, 1), (4455, 2)],
    'bali': [(16132, 2), (16131, .5), (12992, 1)],
    'marrocos': [(4149, 1), (26822, 2), (4285, 3)],
    'tanzania': [(4112, 3), (11343, 3), (11087, 2)],
    'nova-iorque': [(4342, 2), (4442, 1), (4330, 6)],
    'italia': [(4161, 2), (4469, 1), (11039, 1)],
    'islandia': [(48407, 4), (8086, 3), (26939, 1)],
    'grecia': [(30380, 3), (31651, 3), (30375, 3)],
    'dubai': [(31005, 1), (28602, 1), (31033, 1)],
    'egito': [(45403, 2), (45393, 2), (45397, 2)],
}
# topo: (clip, início, centro horizontal do corte vertical 0..1) — só planos em Full HD ou 4K
HERO = [(2890, .3, .40), (2883, 1, .50), (4403, 1, .80), (4342, 2, .78), (4149, 1, .50), (4285, 3, .45)]


def film(shots, out, w, h, crf):
    seq = shots + [shots[0]]                      # repete o primeiro plano para fechar o loop
    cmd = ['ffmpeg', '-y', '-loglevel', 'error']
    for shot in seq:
        cmd += ['-ss', str(shot[1]), '-t', str(SEG + .2), '-i', str(CLIPS / ('%d.mp4' % shot[0]))]
    w2, h2 = int(w * (1 + PUSH) / 2 + 1) * 2, int(h * (1 + PUSH) / 2 + 1) * 2
    fc = []
    for i, shot in enumerate(seq):
        cx = shot[2] if len(shot) > 2 else .5
        z = '(1+%s*t/%s)/%s' % (PUSH, SEG, 1 + PUSH)
        fc.append(
            '[%d:v]fps=25,trim=duration=%s,setpts=PTS-STARTPTS,'
            'scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d:(iw-ow)*%s:(ih-oh)/2,'
            "scale=w='trunc(%d*%s/2)*2':h='trunc(%d*%s/2)*2':eval=frame:flags=bicubic,crop=%d:%d,"
            '%s,setsar=1,format=yuv420p[v%d]' % (i, SEG, w2, h2, w2, h2, cx, w2, z, h2, z, w, h, GRADE, i))
    last = 'v0'
    for i in range(1, len(seq)):
        fc.append('[%s][v%d]xfade=transition=fade:duration=%s:offset=%s[x%d]' % (last, i, FADE, i * (SEG - FADE), i))
        last = 'x%d' % i
    total = len(shots) * (SEG - FADE)
    fc.append('[%s]trim=start=%s:duration=%s,setpts=PTS-STARTPTS[o]' % (last, FADE, total))
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[o]', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf),
            '-pix_fmt', 'yuv420p', '-g', '50', '-movflags', '+faststart', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-colorspace', 'bt709', str(out)]
    subprocess.run(cmd, check=True)


def still(video, t, out, w):
    tmp = out.with_suffix('.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(t), '-i', str(video), '-frames:v', '1', str(tmp)], check=True)
    im = Image.open(tmp).convert('RGB')
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(out, 'WEBP', quality=78, method=6)
    tmp.unlink()


(IMG / 'v').mkdir(exist_ok=True)
if 'so-hero' not in sys.argv:
    for tid, shots in TRIPS.items():
        out = IMG / 'v' / (tid + '.mp4')
        film(shots, out, 1280, 720, 25)
        for k in range(3):
            still(out, k * 4 + 1.6, IMG / ('%s-%d.webp' % (tid, k + 1)), 1100)
        print(tid, round(out.stat().st_size / 1e6, 2), 'MB', flush=True)
film(HERO, IMG / 'hero.mp4', 1920, 1080, 27)
still(IMG / 'hero.mp4', .2, IMG / 'hero-poster.webp', 1600)
film(HERO, IMG / 'hero-m.mp4', 1080, 1920, 28)
still(IMG / 'hero-m.mp4', .2, IMG / 'hero-m-poster.webp', 720)
for f in ('hero.mp4', 'hero-m.mp4'):
    print(f, round((IMG / f).stat().st_size / 1e6, 2), 'MB')
