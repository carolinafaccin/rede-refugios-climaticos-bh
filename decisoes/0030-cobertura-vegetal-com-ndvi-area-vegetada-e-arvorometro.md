# ADR-0030: Medir a cobertura vegetal com NDVI, área vegetada da SMPU e Arvorômetro

## Status

Accepted — 2026-10-28. Vale a partir do cenário `v3`. Complementado pelo [ADR-0036](0036-inventario-arboreo-na-cobertura-vegetal.md), que soma o inventário arbóreo como quarto componente.

## Contexto

O critério de cobertura arbórea (peso 0,15) era só o NDVI do Landsat 8/9 de 2020 a 2024. A GCLIM concordou com o NDVI e pediu para cruzá-lo com o inventário de arborização e o Arvorômetro, com peso menor para o Arvorômetro (item 3c). Em 27/10 chegaram o Arvorômetro (177.111 plantios de 2020 a 2026, com coordenada), a classificação de área vegetada da SMPU (CBERS-4, 2025, em densa, rasteira ou urbana arborizada e ausência de vegetação) e o indicador de área vegetada por habitante por regional. O inventário de arborização não foi enviado.

## Decisão

O critério passa a ser a média ponderada (ADR-0029) de três componentes, todos com sentido de "mais verde", e entra invertido no índice:

- **NDVI** médio da célula, peso 1.
- **Área vegetada**: fração da célula com vegetação na classificação da SMPU, com a densa contando inteira e a rasteira ou urbana arborizada pela metade, peso 0,5, porque mistura terreno público e privado.
- **Arvorômetro**: plantios por km², peso 0,5, porque o plantio recente ainda não dá sombra.

O indicador de área vegetada por habitante não entra como componente: é um valor por regional, que criaria degraus nas divisas, e vem da mesma classificação já usada célula a célula. O NDVI sozinho continua definindo a tipologia Verde (`arborizacao.ndvi`).

## Alternativas consideradas

- **Só NDVI (anterior)**: não usa as bases da prefeitura.
- **Três componentes com a regra de 1 e 0,5 (escolhida)**: atende ao pedido e mantém o NDVI como base.
- **Área vegetada por habitante por regional**: dado oficial, mas grosseiro demais para um índice por hexágono.

## Consequências

- Positivas: o critério usa as bases da prefeitura. NDVI e área vegetada têm correlação de 0,92, o que confirma o NDVI; o Arvorômetro (0,17) traz informação nova.
- Negativas / trade-offs: o Arvorômetro é muito concentrado em parques (a mediana por célula é quase zero), então mexe pouco no resultado. O inventário arbóreo segue faltando.
- Confiança: Média.

## Referências

- `src/indicadores/arborizacao.py`
