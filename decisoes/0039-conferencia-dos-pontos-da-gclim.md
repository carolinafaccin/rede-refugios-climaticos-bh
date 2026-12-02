# ADR-0039: Conferir os pontos da GCLIM contra a rede sem mudar o cálculo

## Status

Accepted — 2026-11-09. Complementa o [ADR-0024](0024-areas-de-busca-e-de-influencia.md) e o [ADR-0038](0038-dez-refugios-no-hipercentro.md). Vale a partir do cenário `v4`. A Decisão 3 foi substituída no mesmo dia pelo [ADR-0040](0040-refugio-em-implantacao-no-calculo.md): o refúgio em implantação passou a entrar no cálculo.

## Contexto

Na reunião de 09/11/2026, a GCLIM pediu para conferir se os locais que a prefeitura já levantou como possíveis refúgios batem com a metodologia. No mesmo dia, enviou dois KML: 37 áreas elegíveis na cidade (Arquivo 1) e 14 áreas vistoriadas em vilas e favelas (Arquivo 2), além de um refúgio em implantação na Rua Goiás, no Hipercentro. A v4 é entregue em 10/11/2026, e o combinado é que a conferência não mude o cálculo.

## Decisão

1. Cada ponto é comparado com a rede de 206 áreas pela caminhada na rede de ruas até a área prioritária mais próxima, com as mesmas faixas da entrega: até 300 m (área de busca) o ponto **coincide com uma área prioritária**; até 800 m (área de influência) está **coberto pela rede**; acima disso, fica **fora da rede**. Também se registra o nível do hexágono e a regional.
2. Os pontos não entram em nenhuma etapa do cálculo. Ficam numa camada própria do GeoPackage (`pontos_gclim`), num slide e numa prancha A1. A configuração está em `conferencia` no JSON da cidade.
3. ~~O refúgio em implantação também fica fora do cálculo.~~ Substituída pelo ADR-0040. Os refúgios existentes entram no critério de distância ao resfriamento e afastam candidatos; somar um terceiro mudaria o índice e a seleção da cidade toda. Ele aparece no mapa do Hipercentro e na conferência, e o Hipercentro chega a 12 refúgios com 10 áreas novas (ADR-0038).

## Alternativas consideradas

- **Contar se o ponto cai dentro do polígono da área de busca**: pontos dentro de praças ou longe da rua ficam fora do polígono mesmo a poucos metros da área; a caminhada entre nós da rede é a mesma medida dos polígonos e não tem esse problema.
- **Usar os pontos como candidatos ou forçar a seleção a passar por eles**: mudaria o cálculo, o que não foi pedido e não cabe no prazo.
- **Pôr o refúgio em implantação como refúgio existente, com 9 áreas novas no Hipercentro (escolha da GCLIM)**: mudaria o índice e a seleção da cidade toda; fica para uma próxima versão, quando ele estiver implantado.

## Consequências

- Resultado (rede final da v4, com o refúgio em implantação no cálculo): dos 51 pontos, 14 coincidem com uma área prioritária, 31 estão cobertos pela rede e 6 ficam fora, todos entre 805 e 982 m de caminhada. 47 estão em hexágonos de nível V a VII.
- Confiança: Alta para a medida; os pontos e as faixas são os da prefeitura e da entrega.
