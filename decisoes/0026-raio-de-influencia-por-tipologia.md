# ADR-0026: Medir a cobertura com o raio de influência de cada tipologia

## Status

Superseded pelo [ADR-0037](0037-raio-unico-de-800-m.md) — 2026-11-09. Valeu no cenário `v3`.

## Contexto

Até a v2, todo refúgio cobria a população a até 800 m de percurso. No parecer de 16/10/2026 (item 2), a GCLIM definiu a área de influência por tipologia: 600 m para o refúgio urbano, 1 km para o verde e 800 m para o institucional, com acesso da população ao refúgio de até 800 m.

## Decisão

Na seleção por tipologia (ADR-0022), cada candidato capta a população a até o raio da sua tipologia, medido pela rede de caminhada. A cobertura da rede é a população dentro da área de influência de algum refúgio. O raio fica em `metas.raio_por_tipologia`, e `raio_cobertura_m` (800 m) segue como valor padrão e como referência do acesso no mapa de cobertura. A camada `area_de_influencia` do GeoPackage (ADR-0024) usa o mesmo raio por tipologia.

## Alternativas consideradas

- **800 m para todos (anterior)**: ignora a escala diferente de cada tipologia, que é o que a própria metodologia da GCLIM descreve.
- **Raio por tipologia (escolhida)**: segue a tabela da GCLIM. O verde, que resfria um entorno maior, cobre mais gente; o urbano, que é mobiliário de calçada, cobre menos.
- **Raio por tipologia só nos polígonos, 800 m na seleção**: deixaria a seleção e a área de influência desenhada contando histórias diferentes.

## Consequências

- Positivas: o resultado passa a usar os parâmetros da prefeitura, e a área de influência entregue bate com a cobertura calculada.
- Negativas / trade-offs: com 600 m, cada refúgio urbano cobre menos gente, e chegar à meta de 80% pede mais unidades. O número de 193 refúgios que a GCLIM validou para a v2 muda.
- Confiança: Alta — parâmetro definido pela prefeitura.

## Referências

- [ADR-0022](0022-noventa-urbanos-e-rede-por-tipologia.md), [ADR-0024](0024-areas-de-busca-e-de-influencia.md)
