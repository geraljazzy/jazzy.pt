#!/usr/bin/env python3
"""Monta os filmes do site a partir de filmagens reais (ver CREDITOS.md).

Uso:  python3 montar.py <pasta-dos-clips> <pasta-img-do-site>
Cada viagem: 3 planos de 4 s com passagem suave, loop perfeito de 12 s (img/v/<id>.mp4)
e 3 fotogramas (img/<id>-1..3.webp). Hero: 6 planos, loop de 24 s (img/hero.mp4).
Precisa de ffmpeg e Pillow.
"""
import pathlib
import subprocess
import sys

from PIL import Image

CLIPS, IMG = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
SEG, FADE = 4.5, 0.5

# viagem: [(clip, segundo de início)]
TRIPS = {
    'tailandia': [(7060, 2), (11302, 1), (11046, 1)],
    'maldivas': [(2890, .3), (2883, 1), (1577, 2)],
    'japao': [(30148, 1), (4403, 1), (30141, 1)],
    'bali': [(16132, 2), (16131, .5), (12992, 1)],
    'marrocos': [(26822, 2), (4149, 1), (7320, 1)],
    'tanzania': [(11343, 3), (11087, 2), (11165, 2)],
    'nova-iorque': [(30544, 2), (4442, 1), (30396, 1)],
    'italia': [(27945, 3), (11039, 1), (4161, 2)],
    'islandia': [(48407, 4), (8086, 3), (26939, 1)],
    'grecia': [(30380, 3), (31651, 3), (30375, 3)],
    'dubai': [(31005, 1), (28602, 1), (31033, 1)],
    'egito': [(45403, 2), (45393, 2), (45397, 2)],
}
HERO = [(2890, .3), (30380, 3), (30148, 1), (45403, 2), (11343, 3), (48407, 4)]


def film(shots, out, w, h, crf):
    seq = shots + [shots[0]]                      # repete o primeiro plano para fechar o loop
    cmd = ['ffmpeg', '-y', '-loglevel', 'error']
    for clip, ss in seq:
        cmd += ['-ss', str(ss), '-t', str(SEG), '-i', str(CLIPS / ('%d.mp4' % clip))]
    fc = []
    for i in range(len(seq)):
        fc.append('[%d:v]fps=25,scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d,setsar=1,'
                  'trim=duration=%s,setpts=PTS-STARTPTS,format=yuv420p[v%d]' % (i, w, h, w, h, SEG, i))
    last = 'v0'
    for i in range(1, len(seq)):
        off = i * (SEG - FADE)
        fc.append('[%s][v%d]xfade=transition=fade:duration=%s:offset=%s[x%d]' % (last, i, FADE, off, i))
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
    im.save(out, 'WEBP', quality=74, method=6)
    tmp.unlink()


(IMG / 'v').mkdir(exist_ok=True)
for tid, shots in TRIPS.items():
    out = IMG / 'v' / (tid + '.mp4')
    film(shots, out, 960, 540, 27)
    for k in range(3):
        still(out, k * 4 + 1.6, IMG / ('%s-%d.webp' % (tid, k + 1)), 960)
    print(tid, round(out.stat().st_size / 1e6, 2), 'MB')
film(HERO, IMG / 'hero.mp4', 1440, 810, 26)
still(IMG / 'hero.mp4', .2, IMG / 'hero-poster.webp', 1440)
print('hero', round((IMG / 'hero.mp4').stat().st_size / 1e6, 2), 'MB')
