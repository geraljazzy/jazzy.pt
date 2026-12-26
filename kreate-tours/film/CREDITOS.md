# Filmes do site — fontes

Todos os vídeos são filmagens reais do banco Mixkit (licença Mixkit Stock Video Free:
uso comercial permitido, sem atribuição obrigatória). Nenhuma imagem é gerada.

`montar.py` junta 3 planos de 4 s por viagem (`img/v/<id>.mp4`, 1280×720, loop de 12 s), tira os
fotogramas usados como fotografias (`img/<id>-1..3.webp`) e monta o filme do topo
(`img/hero.mp4`, 6 planos, loop de 24 s).

Descarregar cada clip de `https://assets.mixkit.co/videos/<ID>/<ID>-1080.mp4`
(ou `-720.mp4` quando não existir 1080) para uma pasta, como `<ID>.mp4`.

| Viagem | Clips (ID Mixkit) |
| --- | --- |
| Tailândia | 7060, 11302, 11046 |
| Maldivas | 2890, 2883, 1577 |
| Japão | 4403 (4K), 30148, 4455 |
| Bali | 16132, 16131, 12992 |
| Marrocos | 4149 (4K), 26822, 4285 |
| Tanzânia | 4112, 11343, 11087 |
| Nova Iorque | 4342 (4K), 4442, 4330 |
| Itália | 4161, 4469 (4K), 11039 |
| Islândia | 48407, 8086, 26939 |
| Grécia | 30380, 31651, 30375 |
| Dubai | 31005, 28602, 31033 |
| Egito | 45403, 45393, 45397 |

Topo (só Full HD e 4K): 2890, 2883, 4403, 4342, 4149, 4285. Usar `-2160.mp4` nos clips marcados 4K.
`img/hero-m.mp4` é o corte vertical para telemóvel, enquadrado plano a plano.

Reconstruir: `python3 montar.py <pasta-dos-clips> ../img`
Para usar filmagens próprias da agência: trocar os ficheiros em `img/v/` (12 s, 3 planos de 4 s).
