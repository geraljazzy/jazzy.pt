# Filme do hero — fontes

`img/hero.mp4` (24 s, 1440×810, 30 fps, sem som, loop perfeito) é montado por `render.py`
a partir de fotografias reais com movimento de câmara e passagem enevoada. Não é filmagem.

Fotografias: Unsplash (licença Unsplash, uso comercial permitido, sem atribuição obrigatória).
Descarregar com `https://images.unsplash.com/photo-<ID>?auto=format&w=2800&q=85&fm=jpg`:

| Ordem | Destino | ID |
| --- | --- | --- |
| 1 | Maldivas | 1514282401047-d79a71a590e8 |
| 2 | Santorini | 1570077188670-e3a8d69ac5ff |
| 3 | Quioto | 1493976040374-85c8e12f0c0e |
| 4 | Egito | 1539650116574-8efeb43e2750 |
| 5 | Tanzânia | 1516426122078-c23e76319801 |
| 6 | Islândia | 1476610182048-b716b8518aae |

Miniaturas: 1573843981267-be1999ff37cd, 1542640244-7e672d6cef4e, 1523805009345-7448845a9e53.

Reconstruir: `python3 render.py <pasta-das-fotos> hero.mp4`, depois reduzir para 1440×810 (crf 28).
Para trocar por filmagens próprias: substituir `img/hero.mp4` por um vídeo de 24 s com 6 planos de 4 s.
