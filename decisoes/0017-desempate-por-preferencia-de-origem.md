# ADR-0017: Desempatar candidatos do mesmo hexágono pela origem do ponto

## Status

Accepted — 2026-09-22

## Contexto

Todos os candidatos de um mesmo hexágono recebem o mesmo IPR, porque o índice é
calculado por célula. São 13.472 candidatos elegíveis em 1.414 hexágonos, ou
cerca de dez por célula, então o desempate decide de fato quais sítios entram
na lista de 90.

A primeira tentativa desempatou pela distância do ponto ao parque ou praça mais
próximo, preferindo os mais distantes, por ser uma grandeza contínua que já é
critério do índice. O efeito foi o oposto do pretendido. Um candidato dentro de
uma praça tem distância zero e cai para o fim da fila, de modo que os sítios de
Refúgio Verde eram sistematicamente eliminados. A composição resultante foi de
83 refúgios Urbanos, 5 Verdes e 2 Institucionais.

## Decisão

O desempate segue uma ordem de preferência das origens do ponto candidato,
registrada em `metas.preferencia_de_origem`. A ordem é equipamento
institucional, parque, praça, estação de ônibus, ponto de ônibus e interseção
de vias. A distância ao resfriamento permanece como terceiro critério, para
desempatar dentro da mesma origem.

A ordem prefere o que já é espaço público consolidado, com sombra ou
infraestrutura instalada. É o que a metodologia recomenda ao tratar o Refúgio
Institucional como adaptação de edificação existente e não construção nova, e o
que o Quadro 6 pede ao exigir sombreamento sobre pelo menos metade da área de
permanência.

## Alternativas consideradas

- **Distância ao resfriamento, preferindo os mais distantes**: penaliza os
  sítios dentro de praças e parques, que são exatamente os candidatos a Refúgio
  Verde. Foi o que se mediu.
- **Preferência de origem (escolhida)**: torna explícita e configurável uma
  escolha que antes era efeito colateral, e favorece sítio já público.
- **Sem desempate, na ordem em que o arquivo veio**: reproduzível, mas
  arbitrário, e a composição de tipologias passaria a depender da ordem de
  leitura das camadas.
- **Desempatar pela probabilidade de mortalidade**: é constante dentro de cada
  área de ponderação, que cobre cerca de 38 hexágonos, então não desempata
  candidatos do mesmo hexágono.

## Consequências

- Positivas: as três tipologias passam a ser alcançáveis; a regra fica no JSON
  e pode ser revista com a GCLIM; sítio já público tende a ser mais barato e
  mais rápido de implantar.
- Negativas / trade-offs: a ordem é um julgamento, não uma medida, e privilegia
  custo de implantação sobre exposição do pedestre. Uma interseção movimentada
  de alta circulação pode perder para um equipamento institucional do mesmo
  hexágono, ainda que atenda mais gente em trânsito.
- Confiança: Média — a ordem é ponto de partida e deve ser validada na
  atividade 2.2.

## Referências

- `config/cidades/belo_horizonte.json`, `metas.preferencia_de_origem`
- [ADR-0002](0002-indice-unico-tipologia-depois.md) — a tipologia sai das condições do sítio
