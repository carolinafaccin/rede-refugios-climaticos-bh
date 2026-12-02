# ADR-0035: Medir a ilha de calor com a LST de setembro a abril

## Status

Accepted — 2026-11-03. Substitui o [ADR-0028](0028-lst-de-agosto-a-dezembro.md). Vale a partir do cenário `v3`.

## Contexto

O ADR-0028 adotou a LST de agosto a dezembro, que o parecer escrito da GCLIM (16/10/2026, item 3a) apontava como o período do Protocolo de Calor e do projeto Calor e Saúde. Na reunião de 27/10/2026, a GCLIM disse que o dado de ilha de calor seria "com aquele projeto que vocês têm junto com a WRI, o projeto calor de Belo Horizonte". A estação quente desse projeto, no modelo de mortalidade por calor do pilar de pesquisa do WRI Brasil (relatório de julho de 2026), é de setembro a abril.

## Decisão

O critério de ilha de calor passa a usar `gee/br_h3_res9/lst_set_abr_2014-2024/`, exportado do Google Earth Engine pelo WRI Brasil para MG: Landsat 8/9, setembro a abril de 2014 a 2024, mesmo método do ADR-0028. Mudam só `fontes.lst` e `fontes.lst_coluna`.

## Alternativas consideradas

- **Agosto a dezembro (ADR-0028)**: não é a estação quente do projeto Calor e Saúde.
- **Temperatura do ar do modelo WRF do projeto**: está resumida por área de ponderação (cerca de 30 mil habitantes), grossa demais para a grade H3, e mede o ar, não a superfície.
- **Setembro a abril com a LST do Landsat (escolhida)**.

## Consequências

- Positivas: a ilha de calor usa a mesma estação quente da pesquisa de mortalidade por calor de BH. Os 2.516 hexágonos com valor são os mesmos, e há mais cenas por pixel (mediana de 100, contra 69).
- Efeito no resultado: em BH a LST de setembro a abril é 1,3 °C mais quente na mediana (36,8 °C) e tem correlação de 0,97 com a de agosto a dezembro. O índice tem correlação de 0,99 entre as duas rodadas e 91% das células ficam no mesmo nível; os níveis V a VII passam de 1.985 para 1.941 hexágonos. A rede passa de 195 para 203 áreas (90 urbanas, 102 verdes e 11 institucionais), com 80,1% de cobertura. Os 90 urbanos caem nos mesmos hexágonos; 184 das 195 áreas anteriores se mantêm. O potencial cai de 161 para 140 locais (até 84,7%).
- Negativas / trade-offs: o período inclui os meses chuvosos; o `n_cenas` do produto permite conferir onde há poucas cenas.
- Confiança: Alta.

## Referências

