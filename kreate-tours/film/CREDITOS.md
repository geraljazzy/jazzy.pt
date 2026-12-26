# Filmes do site — fontes

Todos os vídeos são filmagens reais do banco Mixkit (licença Mixkit Stock Video Free:
uso comercial permitido, sem atribuição obrigatória). Nenhuma imagem é gerada.

`montar.py` junta 3 planos de 4 s por viagem (`img/v/<id>.mp4`, loop de 12 s), tira os
fotogramas usados como fotografias (`img/<id>-1..3.webp`) e monta o filme do topo
(`img/hero.mp4`, 6 planos, loop de 24 s).

Descarregar cada clip de `https://assets.mixkit.co/videos/<ID>/<ID>-1080.mp4`
(ou `-720.mp4` quando não existir 1080) para uma pasta, como `<ID>.mp4`.

| Viagem | Clips (ID Mixkit) |
| --- | --- |
| Tailândia | 7060, 11302, 11046 |
| Maldivas | 2890, 2883, 1577 |
| Japão | 30148, 4403, 30141 |
| Bali | 16132, 16131, 12992 |
| Marrocos | 26822, 4149, 7320 |
| Tanzânia | 11343, 11087, 11165 |
| Nova Iorque | 30544, 4442, 30396 |
| Itália | 27945, 11039, 4161 |
| Islândia | 48407, 8086, 26939 |
| Grécia | 30380, 31651, 30375 |
| Dubai | 31005, 28602, 31033 |
| Egito | 45403, 45393, 45397 |

Topo: 2890, 30380, 30148, 45403, 11343, 48407.

Reconstruir: `python3 montar.py <pasta-dos-clips> ../img`
Para usar filmagens próprias da agência: trocar os ficheiros em `img/v/` (12 s, 3 planos de 4 s).
