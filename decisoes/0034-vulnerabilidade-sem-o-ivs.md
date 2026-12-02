# ADR-0034: Tirar o IVS-BH da vulnerabilidade

## Status

Accepted — 2026-10-28. Substitui, em parte, o ADR-0027: a vulnerabilidade passa a ter dois componentes.

## Contexto

O ADR-0027 compôs a vulnerabilidade com o IVS-BH (2012, sobre o Censo 2010), o IQVU-BH invertido e o saneamento do Censo 2022. Na reunião de 27/10/2026, a GCLIM pediu para testar com e sem o IVS-BH e disse que, se o resultado não mudasse, preferia descartá-lo por ser defasado. O IQVU já reúne as variáveis socioeconômicas, menos saneamento.

## Decisão

O cálculo rodou nos dois cenários, `v3` (IVS com peso 0,5, pela regra do ADR-0029) e `v3_sem_ivs`. A vulnerabilidade dos dois tem correlação de 0,96, o índice de 0,99, 86,5% das células ficam no mesmo nível e 186 das cerca de 196 áreas selecionadas caem no mesmo hexágono. Como a diferença é pequena, a vulnerabilidade passa a ser a média do IQVU-BH invertido e do saneamento do Censo 2022, com peso 1 cada (`pesos_componentes.ivs_saude = 0`). O IVS-BH segue calculado e pode voltar mudando o peso.

## Alternativas consideradas

- **Com o IVS pela metade**: quase o mesmo resultado, com um dado de 2012.
- **Sem o IVS (escolhida)**: mais simples e sem a base defasada, como a GCLIM preferiu.

## Consequências

- Positivas: um componente defasado a menos, sem perder o desenho da vulnerabilidade.
- Negativas / trade-offs: a dimensão de saúde só entra pelo tema saúde do IQVU.
- Confiança: Alta.

## Referências

- [ADR-0027](0027-vulnerabilidade-ivs-iqvu-saneamento.md), [ADR-0029](0029-regra-unica-de-subpesos.md)
