# ADR-0023: Saturar a distância ao resfriamento em 800 m antes de normalizar

## Status

Accepted — 2026-10-14. Vale a partir do cenário `v3`.

## Contexto

Na reunião de 14/10/2026 a prefeitura achou o mapa do critério de distância ao resfriamento (slide 19) quase todo branco. A causa é de cálculo. A distância do centro do hexágono ao parque, praça ou refúgio mais próximo tem mediana de 377 m e máximo de 5.054 m, numa cauda de poucas células na Serra do Curral e nas bordas do município. Com o min-max sobre esse intervalo, metade das células fica abaixo de 0,075 e 90% abaixo de 0,19. O critério tem peso 0,15, mas na prática pesava perto de 0,02 na maior parte da cidade, e quem decidia as diferenças entre células era a cauda.

## Decisão

A distância é cortada em 800 m antes da normalização: a nota vai linearmente de 0, junto a um parque ou praça, a 1, a 800 m ou mais. O teto é o mesmo raio de cobertura que a metodologia usa para a caminhada até um refúgio. Acima dele a célula já está fora do alcance de qualquer resfriamento existente, e estar a 2 km ou a 5 km não muda a urgência. O teto fica em `metas.saturacao_m`, que aceita qualquer critério, e o valor bruto continua sem corte na coluna `distancia_resfriamento`.

## Alternativas consideradas

- **Min-max sem corte (anterior)**: a cauda achata o resto da cidade e o critério perde o peso nominal.
- **Corte em 800 m (escolhida)**: o teto tem sentido físico, é o mesmo parâmetro da cobertura, e a escala resultante é legível no mapa.
- **Corte num percentil, como o 95**: resolve a assimetria, mas o teto muda a cada atualização da camada de parques e não tem leitura física.
- **Normalizar por posto (percentil)**: distribui uniformemente, mas apaga a diferença em metros entre células próximas.

## Consequências

- Positivas: o critério volta a pesar o que o peso diz, e o mapa do slide 19 passa a mostrar onde falta resfriamento.
- Negativas / trade-offs: muda o índice inteiro, os níveis V a VII, os candidatos e a seleção. Os resultados da v3 não são comparáveis um a um com os da v2. A distância segue sendo euclidiana a partir do centro do hexágono, e não por percurso.
- Confiança: Alta quanto ao diagnóstico; Média quanto ao valor de 800 m, que pode mudar se a camada de parques e praças do Gustavo trouxer outra densidade de áreas.

## Referências

- `src/demanda.py`, `src/indicadores/resfriamento.py`
- [ADR-0018](0018-selecao-por-cobertura-da-populacao.md), de onde vem o raio de 800 m
