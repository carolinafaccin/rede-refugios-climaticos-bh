# ADR-0003: Calcular a demanda em malha H3 resolução 9

## Status

Accepted — 2026-09-21

## Contexto

A Etapa A precisa de uma unidade espacial para agregar calor, vulnerabilidade,
vegetação e densidade. A Seção 5.2 da metodologia da GCLIM propõe hexágonos H3
na resolução 9, de cerca de 105.000 m², seguindo a ferramenta de Lisboa, e
admite setor censitário ou quadrícula de 200 m como alternativa de transição.

Os dados de temperatura de superfície e de NDVI já disponíveis no catálogo
bruto estão agregados exatamente nessa malha.

## Decisão

A demanda é calculada em hexágonos H3 resolução 9. Belo Horizonte tem cerca de
2.500 células nessa malha, com área média medida de 113.362 m².

Não existe um nível intermediário na resolução 10. Os filtros de elegibilidade
são atributos de ponto e de linha, como declividade do trecho e distância à
rede de água, e são avaliados no ponto candidato, não agregados num hexágono
menor. O fluxo é grade resolução 9 para demanda, depois pontos candidatos para
elegibilidade.

## Alternativas consideradas

- **Setor censitário**: dispensaria interpolação do Censo, mas os setores de
  Belo Horizonte são menores e muito desiguais, e os dados de satélite já
  disponíveis teriam de ser reagregados.
- **Quadrícula de 200 m**: mesma lógica de ponderação, sem nenhuma vantagem
  sobre o H3, e fora do padrão dos repositórios irmãos.
- **H3 resolução 9 (escolhida)**: é o que a metodologia propõe, coincide com os
  dados já disponíveis e é compatível com a ferramenta de Lisboa que inspira o
  programa.
- **H3 resolução 10 como nível intermediário**: o catálogo em resolução 10 não
  cobre Minas Gerais, e os filtros de sítio não são atributos de área.

## Consequências

- Positivas: os dois indicadores mais pesados do índice chegam prontos na malha
  certa; a malha é comparável entre municípios e entre projetos.
- Negativas / trade-offs: o hexágono de 113.000 m² é grosseiro demais para
  distinguir dois sítios da mesma quadra, o que é resolvido pela Etapa B; a
  interpolação do Censo para a malha introduz erro próprio.
- Confiança: Alta — é a proposta da própria metodologia e coincide com o dado.

## Referências

- [ADR-0012](0012-ponte-h3-setor-por-sobreposicao.md) — como o Censo chega à malha
