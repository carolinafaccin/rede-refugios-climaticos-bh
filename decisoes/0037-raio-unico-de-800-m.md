# ADR-0037: Voltar ao raio de influência de 800 m para todas as tipologias

## Status

Accepted — 2026-11-09. Substitui o [ADR-0026](0026-raio-de-influencia-por-tipologia.md). Vale a partir do cenário `v4`.

## Contexto

Na v3, cada tipologia tinha o seu raio de influência (600 m o urbano, 1 km o verde, 800 m o institucional), pela tabela do parecer da GCLIM de 16/10/2026. Com 600 m, os 90 urbanos passaram a cobrir 39,4% da população, contra 56% na v2. Na reunião de 09/11/2026, a GCLIM pediu um raio de 800 m para todos os refúgios, independente da tipologia.

## Decisão

Sai `metas.raio_por_tipologia` do JSON, e todas as tipologias usam `metas.raio_cobertura_m` (800 m de caminhada), na seleção, na cobertura e na camada `area_de_influencia` do GeoPackage. O código continua aceitando `raio_por_tipologia`, para refazer a v3.

## Alternativas consideradas

- **Raio por tipologia (v3)**: segue a tabela do parecer, mas a GCLIM preferiu o raio único na reunião de 09/11.
- **800 m para todas (escolhida)**: é o acesso de até 800 m que a própria meta de 2030 usa, e deixa a área de influência igual para quem lê o mapa.

## Consequências

- Efeito no resultado (rodada só com esta mudança e o espaçamento do Hipercentro, sem o mínimo do ADR-0038): os 90 urbanos cobrem 56,5% da população; a rede tem 193 áreas (90 urbanas, 82 verdes e 21 institucionais) para 80,0%. Com o mínimo do Hipercentro, a v4 tem 201 áreas (90, 92 e 19), com os urbanos cobrindo 54,3%.
- O verde perde a vantagem de raio que tinha na v3, e os institucionais ganham espaço na fase de adaptação.
- Confiança: Alta — parâmetro definido pela prefeitura.
