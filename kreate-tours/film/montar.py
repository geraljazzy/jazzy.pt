#!/usr/bin/env python3
"""Monta os filmes do site a partir de filmagens reais em 4K (ver CREDITOS.md).

Uso:  python3 montar.py <pasta-dos-clips> <pasta-img-do-site> [so-hero] [so:<viagem>]
A pasta dos clips tem um ficheiro <id>.mp4 por vídeo do Pexels.
Cada viagem: 4 planos de 4 s, loop perfeito de 16 s, em dois tamanhos
(img/v/<id>.mp4 a 1280x720 e img/v/hd/<id>.mp4 a 1920x1080)
e 4 fotogramas (img/<id>-1..4.webp).
Topo: 6 planos, loop de 24 s, em três cortes: img/hero.mp4 (1920x1080),
img/hero-4k.mp4 (3840x2160, ecrãs grandes) e img/hero-m.mp4 (1080x1920,
telemóvel, enquadrado plano a plano).
Todos os planos levam um avanço lento de câmara e um acerto de cor comum.
Precisa de ffmpeg e Pillow.
"""
import pathlib
import subprocess
import sys

from PIL import Image

CLIPS, IMG = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
SEG, FADE, PUSH, FPS = 4.5, 0.5, 0.04, 30
GRADE = 'eq=contrast=1.04:saturation=1.08,unsharp=5:5:0.3:5:5:0'

# viagem: [(vídeo do Pexels, segundo de início)]
TRIPS = {
    'tailandia': [(35875154, 2), (11719472, 1.5), (32150461, 3), (11357202, 2)],
    'maldivas': [(4188463, 2), (4701090, 2), (4233874, 2), (1675437, 1)],
    'japao': [(38781623, 1.5), (37541923, 1.5), (31456321, 1.5), (18413833, 1.5)],
    'bali': [(3191657, 2), (8398057, 2), (35357502, 3), (34690737, 2)],
    'marrocos': [(34535420, 1.5), (4959395, 3), (34755697, 3), (26731547, 3.2)],
    'tanzania': [(6168935, 3), (17852442, 2), (11760750, 3), (6168544, 3)],
    'nova-iorque': [(8491141, 2), (4865714, 3), (34118777, 2), (31251003, 3)],
    'italia': [(36484574, 2), (20606511, 2), (36328558, 3), (19910012, 3)],
    'brasil': [(35933207, 12), (40007837, 3), (18420377, 3), (32098329, 3)],
    'islandia': [(32893527, 2), (29477448, 3), (29204052, 3), (39339485, 1.5)],
    'grecia': [(32558783, 1.5), (32547016, 1.5), (37903904, 2), (34364061, 3)],
    'dubai': [(31942008, 2), (5057522, 1.5), (19376562, 0), (34529252, 1)],
    'peru': [(29837362, 2), (29887135, 2), (29350442, 3), (20771430, 3)],
    'egito': [(10717893, 3), (41326895, 1.5), (35695240, 1.5), (41326884, 2)],
}
# topo: (vídeo, início, enquadramento no corte horizontal, enquadramento no corte vertical)
# enquadramento = (ampliação, posição horizontal 0..1, posição vertical 0..1) do recorte
C = (1, .5, .5)
HERO = [(35933207, 12, C, (1, .53, .5)), (10717893, 5, C, (1, .38, .5)), (35875154, 2, C, C),
        (32558783, 1.5, (1.25, .9, 1), (1.3, .95, 1)), (32893527, 2, C, C), (36484574, 2, (1.2, .5, .9), (1.25, .5, 1))]


def film(shots, out, w, h, crf, maxrate=None, frame=None):
    seq = shots + [shots[0]]                      # repete o primeiro plano para fechar o loop
    cmd = ['ffmpeg', '-y', '-loglevel', 'error']
    for shot in seq:
        cmd += ['-ss', str(shot[1]), '-t', str(SEG + .2), '-i', str(CLIPS / ('%d.mp4' % shot[0]))]
    w2, h2 = int(w * (1 + PUSH) / 2 + 1) * 2, int(h * (1 + PUSH) / 2 + 1) * 2
    fc = []
    for i, shot in enumerate(seq):
        zf, cx, cy = shot[frame] if frame else C
        z = '(1+%s*t/%s)/%s' % (PUSH, SEG, 1 + PUSH)
        fc.append(
            '[%d:v]fps=%d,trim=duration=%s,setpts=PTS-STARTPTS,'
            'scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d:(iw-ow)*%s:(ih-oh)*%s,'
            "scale=w='trunc(%d*%s/2)*2':h='trunc(%d*%s/2)*2':eval=frame:flags=bicubic,crop=%d:%d,"
            '%s,setsar=1,format=yuv420p[v%d]' % (i, FPS, SEG, int(w2 * zf / 2) * 2, int(h2 * zf / 2) * 2, w2, h2, cx, cy, w2, z, h2, z, w, h, GRADE, i))
    last = 'v0'
    for i in range(1, len(seq)):
        fc.append('[%s][v%d]xfade=transition=fade:duration=%s:offset=%s[x%d]' % (last, i, FADE, i * (SEG - FADE), i))
        last = 'x%d' % i
    total = len(shots) * (SEG - FADE)
    fc.append('[%s]trim=start=%s:duration=%s,setpts=PTS-STARTPTS[o]' % (last, FADE, total))
    cap = ['-maxrate', '%dk' % maxrate, '-bufsize', '%dk' % (2 * maxrate)] if maxrate else []
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[o]', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), *cap,
            '-pix_fmt', 'yuv420p', '-g', '60', '-movflags', '+faststart', '-color_primaries', 'bt709', '-color_trc', 'bt709',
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


def encode(src, out, w, crf, maxrate):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(src), '-vf', 'scale=%d:-2:flags=lanczos' % w, '-an',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-maxrate', '%dk' % maxrate, '-bufsize', '%dk' % (2 * maxrate),
                    '-pix_fmt', 'yuv420p', '-g', '60', '-movflags', '+faststart', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-colorspace', 'bt709', str(out)], check=True)


only = [a[3:] for a in sys.argv if a.startswith('so:')]
(IMG / 'v' / 'hd').mkdir(parents=True, exist_ok=True)
if 'so-hero' not in sys.argv:
    for tid, shots in TRIPS.items():
        if only and tid not in only:
            continue
        master = IMG / 'v' / (tid + '.master.mp4')
        film(shots, master, 1920, 1080, 16)
        for k in range(len(shots)):
            still(master, k * 4 + 1.8, IMG / ('%s-%d.webp' % (tid, k + 1)), 1400)
        sd, hd = IMG / 'v' / (tid + '.mp4'), IMG / 'v' / 'hd' / (tid + '.mp4')
        encode(master, sd, 1280, 26, 2000)      # cartões e telemóvel
        encode(master, hd, 1920, 25, 4500)      # página de detalhe em ecrãs largos
        master.unlink()
        print(tid, round(sd.stat().st_size / 1e6, 2), round(hd.stat().st_size / 1e6, 2), 'MB', flush=True)
film(HERO, IMG / 'hero.mp4', 1920, 1080, 25, 4500, 2)
still(IMG / 'hero.mp4', .2, IMG / 'hero-poster.webp', 1920)
film(HERO, IMG / 'hero-m.mp4', 1080, 1920, 26, 3000, 3)
still(IMG / 'hero-m.mp4', .2, IMG / 'hero-m-poster.webp', 900)
film(HERO, IMG / 'hero-4k.mp4', 3840, 2160, 27, 12000, 2)
for f in ('hero.mp4', 'hero-m.mp4', 'hero-4k.mp4'):
    print(f, round((IMG / f).stat().st_size / 1e6, 2), 'MB')
