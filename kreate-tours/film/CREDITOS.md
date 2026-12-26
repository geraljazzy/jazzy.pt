# Filmes do site — fontes

Todos os vídeos são filmagens reais do banco Pexels (licença Pexels: uso comercial
permitido, sem atribuição obrigatória). Nenhuma imagem é gerada.

`montar.py` junta 4 planos de 4 s por viagem (loop de 16 s, em `img/v/<id>.mp4` a 1280×720 e `img/v/hd/<id>.mp4` a 1920×1080), tira os
fotogramas usados como fotografias (`img/<id>-1..4.webp`) e monta o filme do topo (6 planos,
loop de 24 s) em três cortes: `img/hero.mp4` (1920×1080), `img/hero-4k.mp4` (3840×2160, só
servido a ecrãs grandes) e `img/hero-m.mp4` (vertical, telemóvel, enquadrado plano a plano).

Descarregar cada vídeo em 4K de `https://www.pexels.com/download/video/<ID>/?h=2160&w=3840`
para uma pasta, como `<ID>.mp4`. A página de cada vídeo é `https://www.pexels.com/video/<ID>/`.

| Viagem | Vídeos (ID Pexels), pela ordem dos planos |
| --- | --- |
| Tailândia | 35875154 Phi Phi, 11719472 lagoa Pileh, 32150461 Buda dourado, 11357202 Wat Arun |
| Maldivas | 4188463 praia, 4701090 villas (Full HD), 4233874 banco de areia, 1675437 pôr do sol |
| Japão | 38781623 pagode Chureito, 37541923 Kinkaku-ji, 31456321 cerejeiras, 18413833 Shibuya |
| Bali | 3191657 arrozais, 8398057 Ulun Danu, 35357502 Uluwatu, 34690737 Tanah Lot |
| Marrocos | 34535420 caravana, 4959395 Koutoubia, 34755697 Chefchaouen, 26731547 medina |
| Tanzânia | 6168935 zebras, 17852442 girafas, 11760750 elefante, 6168544 Zanzibar |
| Nova Iorque | 8491141 skyline (1440p), 4865714 Ponte de Brooklyn, 34118777 Central Park, 31251003 Times Square |
| Itália | 36484574 Florença, 20606511 Coliseu (1440p), 36328558 Veneza, 19910012 Positano |
| Brasil | 35933207 Cristo Redentor, 40007837 Pão de Açúcar, 18420377 Copacabana, 32098329 Ipanema |
| Islândia | 32893527 Skógafoss, 29477448 lagoa glaciar, 29204052 Vestrahorn, 39339485 praia negra |
| Grécia | 32558783 Oia, 32547016 Santorini, 37903904 Acrópole, 34364061 enseada em Rodes |
| Dubai | 31942008 skyline, 5057522 Marina, 19376562 deserto, 34529252 Downtown à noite |
| Peru | 29837362 Machu Picchu, 29887135 Vale Sagrado, 29350442 Vinicunca, 20771430 Cusco |
| Egito | 10717893 pirâmides, 41326895 Esfinge, 35695240 camelos, 41326884 pôr do sol |

Topo: 35933207, 10717893, 35875154, 32558783, 32893527, 36484574.
