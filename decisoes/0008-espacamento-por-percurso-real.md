# ADR-0008: Espaçar os refúgios por percurso real de 600 m

## Status

Superseded by ADR-0018 — 2026-09-22. Originalmente Accepted — 2026-09-21.

## Contexto

Sem uma restrição de espaçamento, uma seleção por pontuação põe os 90 pontos
empilhados nas mesmas poucas quadras de maior calor e vulnerabilidade. A ata de
16 de setembro pede explicitamente para tratar a distância entre refúgios. A
metodologia fala em percurso real de até 600 m entre refúgios contíguos e numa
meta de 80% da população a até 800 m de algum refúgio.

## Decisão

A seleção gulosa rejeita candidato que esteja a menos de 600 m de percurso real
de um já selecionado. A distância é medida sobre a rede de caminhada do
OpenStreetMap, não em linha reta.

O cálculo é barato apesar de parecer caro. Para cada ponto já selecionado basta
uma busca de Dijkstra com corte em 600 m a partir do nó da rede mais próximo, o
que bloqueia de uma vez todos os candidatos alcançáveis. São no máximo 90
buscas com corte curto, e não uma matriz de distâncias entre todos os
candidatos.

O parâmetro fica em `metas.distancia_minima_m`, com
`metas.distancia_minima_metrica` definindo se a medida é percurso real ou
euclidiana. Fica registrado o valor de recuo de 400 m euclidianos em
`metas.distancia_minima_fallback_m`, para o caso de a rede de caminhada não
estar disponível ao replicar para outra cidade.

## Alternativas consideradas

- **400 m euclidianos**: barato e suficiente para evitar empilhamento, mas
  subestima a separação real onde há barreira, como córrego, viaduto ou
  quarteirão fechado, que é comum em Belo Horizonte.
- **600 m euclidianos**: usa o número da metodologia, mas aplicado a uma
  métrica diferente da que ela define.
- **600 m de percurso real (escolhida)**: é o número e a métrica que a
  metodologia especifica, e o custo computacional é baixo com busca por corte.

## Consequências

- Positivas: o número no relatório é o da metodologia, medido como ela define;
  a mesma rede serve à meta de cobertura de 800 m e ao critério de acessibilidade
  em vilas e favelas, onde a distância euclidiana é especialmente enganosa.
- Negativas / trade-offs: acrescenta dependência de `osmnx` e da rede do
  OpenStreetMap, cuja completude varia; exige baixar e cachear o grafo de
  caminhada do município.
- Confiança: Alta — o parâmetro é configurável e tem recuo definido.
