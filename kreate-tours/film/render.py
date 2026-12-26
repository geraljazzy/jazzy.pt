#!/usr/bin/env python3
"""Filme do hero da Kreate Tours: 6 destinos reais, 4 s cada, loop perfeito de 24 s.

Uso:  python3 render.py <pasta-das-fotos> <saida.mp4> [--proxy]
Precisa de: numpy, opencv-python-headless, ffmpeg.
As fotografias (Unsplash, ver CREDITOS.md) ficam fora do repositório; descarregar com w=2800.
"""
import math
import subprocess
import sys

import cv2
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
PROXY = '--proxy' in sys.argv
W, H, FPS = (640, 360, 30) if PROXY else (1600, 900, 30)
SHOT, WIPE = 4.0, 1.0            # segundos por destino / duração da passagem
EDGE = 0.36                      # largura da orla suave da passagem (fração do ecrã)

# (ficheiro, início (cx, cy, zoom), fim (cx, cy, zoom)) — cx/cy em fração da fotografia, zoom 1 = enche o ecrã
SHOTS = [
    ('1514282401047-d79a71a590e8', (.50, .36, 1.00), (.50, .52, 1.06)),   # Maldivas: sobrevoo
    ('1570077188670-e3a8d69ac5ff', (.52, .52, 1.00), (.48, .50, 1.12)),   # Santorini: aproximação
    ('1493976040374-85c8e12f0c0e', (.44, .50, 1.10), (.56, .47, 1.10)),   # Quioto: travelling lateral
    ('1539650116574-8efeb43e2750', (.50, .56, 1.14), (.50, .50, 1.00)),   # Egito: recuo
    ('1516426122078-c23e76319801', (.56, .50, 1.08), (.45, .50, 1.12)),   # Tanzânia: travelling lateral
    ('1476610182048-b716b8518aae', (.47, .54, 1.00), (.53, .48, 1.11)),   # Islândia: aproximação
]
N = len(SHOTS)
TOTAL = N * SHOT


def load(name):
    im = cv2.imread('%s/%s.jpg' % (SRC, name), cv2.IMREAD_COLOR)
    h, w = im.shape[:2]
    k = max(W / w, H / h) * 1.22          # margem para o zoom máximo sem ampliar acima de 1:1
    if k < 1:
        im = cv2.resize(im, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA)
    f = im.astype(np.float32) / 255.0
    f = np.clip((f - .5) * 1.04 + .5 + .012, 0, 1)   # contraste leve, pretos um nada levantados
    return f


PLATES = [load(s[0]) for s in SHOTS]


def view(i, u):
    """Enquadramento do destino i no instante u (0..1), amostrado em subpixel."""
    im = PLATES[i]
    h, w = im.shape[:2]
    (x0, y0, z0), (x1, y1, z1) = SHOTS[i][1], SHOTS[i][2]
    cx, cy, z = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u
    s = max(W / w, H / h) * z             # escala fotografia -> ecrã
    vw, vh = W / s, H / s
    px = min(max(cx * w, vw / 2), w - vw / 2)
    py = min(max(cy * h, vh / 2), h - vh / 2)
    m = np.float32([[s, 0, W / 2 - px * s], [0, s, H / 2 - py * s]])
    return cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def ease(t):
    return 4 * t * t * t if t < .5 else 1 - (-2 * t + 2) ** 3 / 2


XS = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]      # 0 = esquerda, 1 = direita
YS = np.linspace(-1, 1, H, dtype=np.float32)[:, None, None]


def frame(t):
    i = int(t // SHOT) % N
    local = t - i * SHOT                  # 0..SHOT dentro do destino i
    u_span = SHOT + WIPE                  # cada destino move-se durante a entrada + a sua estadia
    cur = view(i, (local + WIPE) / u_span)
    rest = SHOT - local
    if rest >= WIPE:
        return cur
    q = 1 - rest / WIPE                   # 0..1 dentro da passagem para o destino seguinte
    p = ease(q)
    nxt = view((i + 1) % N, (q * WIPE) / u_span)
    lead = p * (1 + EDGE)                 # a orla entra pela direita e sai pela esquerda
    a = np.clip((XS - (1 - lead)) / EDGE, 0, 1)
    a = a * a * (3 - 2 * a)
    out = cur * (1 - a) + nxt * a
    # névoa clara a acompanhar a orla, como uma nuvem a passar
    centre = 1 - lead + EDGE / 2
    haze = np.exp(-((XS - centre) / .13) ** 2) * (1 - .35 * YS * YS) * math.sin(math.pi * q) * .5
    tint = np.float32([.93, .96, 1.0])    # BGR: branco ligeiramente quente
    return out + (tint - out) * haze


def main():
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '30' if PROXY else '25', '-pix_fmt', 'yuv420p',
           '-g', str(FPS * 2), '-movflags', '+faststart', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', OUT]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = round(TOTAL * FPS)
    for k in range(n):
        f = frame(k / FPS)
        enc.stdin.write((np.clip(f, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    print(OUT, n, 'frames')


if __name__ == '__main__':
    main()
