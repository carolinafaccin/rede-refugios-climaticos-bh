# ADR-0028: Medir a ilha de calor com a LST de agosto a dezembro

## Status

Superseded by [ADR-0035](0035-lst-de-setembro-a-abril.md) — 2026-11-03. Era Accepted em 2026-10-19.

## Contexto

Até a v2, o critério de ilha de calor (peso 0,30) usava a LST média de todas as imagens Landsat 8 de 2014 a 2024, sem filtro sazonal. No parecer de 16/10/2026 (item 3a), a GCLIM pediu o período do Protocolo de Calor de Belo Horizonte, que também é a base do projeto Calor e Saúde: agosto a dezembro, fim do inverno e primavera, quando a cidade registra as maiores temperaturas.

## Decisão

O critério passa a usar `gee/br_h3_res9/lst_ago_dez_2014-2024/`, exportado do Google Earth Engine pelo WRI Brasil para MG: Landsat 8/9, agosto a dezembro de 2014 a 2024, mesmo método do `lst_verao` (máscara de nuvem e sombra, círculo de 174 m em volta do centro do hexágono, escala de 100 m). O arquivo, a coluna do valor e a do município ficam em `fontes.lst`, `fontes.lst_coluna` e `fontes.lst_coluna_mun`, e `fontes.lst` aceita um padrão com `*` para ler os lotes do export.

## Alternativas consideradas

- **Média anual (anterior)**: mistura o inverno, que não é quando o refúgio é usado.
- **Verão, dezembro a março (`lst_verao_2015-2024/`)**: já existia, mas não é o período que a prefeitura usa.
- **Agosto a dezembro (escolhida)**: o período pedido, no mesmo intervalo de anos da LST anterior.

## Consequências

- Positivas: o critério fala a mesma língua do Protocolo de Calor da prefeitura. Em BH, a LST de agosto a dezembro é em média 2,5 °C mais quente que a anual, com correlação de 0,95 entre as duas por hexágono: o desenho da ilha de calor quase não muda, e o índice muda pouco por este critério.
- Negativas / trade-offs: 2.516 hexágonos têm valor, contra 2.569 na média anual, porque há menos cenas sem nuvem nesses meses. Célula sem valor fica com zero no critério, como antes.
- Confiança: Alta.

## Referências

