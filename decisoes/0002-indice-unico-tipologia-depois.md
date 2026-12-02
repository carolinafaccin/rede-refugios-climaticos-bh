# ADR-0002: Calcular um índice único e atribuir a tipologia depois

## Status

Accepted — 2026-09-21

## Contexto

A rede de refúgios climáticos de Belo Horizonte tem três tipologias, o Refúgio
Urbano, o Refúgio Verde e o Refúgio Institucional. Era preciso decidir se cada
tipologia teria seu próprio índice de priorização ou se haveria um índice só.

Os critérios de demanda são os mesmos para as três. Calor, vulnerabilidade,
falta de sombra e distância ao resfriamento mais próximo não mudam conforme o
mobiliário que será instalado. O que muda é o que o sítio já é fisicamente.

## Decisão

O pipeline calcula um único Índice de Prioridade Territorial e atribui a
tipologia depois, pelas condições do próprio sítio candidato. Equipamento
público em funcionamento vira Institucional, sítio com porte arbóreo ou corpo
d'água e pelo menos 40 m² permeáveis vira Verde, e logradouro de alta
circulação sem potencial arbóreo imediato vira Urbano. A tipologia é uma coluna
da saída, não um pipeline separado.

Isso segue a Seção 5.7 da metodologia da GCLIM, que lê a tipologia à luz das
condições físicas da área já priorizada, e não da sua pontuação.

## Alternativas consideradas

- **Três índices, um por tipologia**: triplicaria o trabalho de calibração com
  a GCLIM e produziria três listas para conciliar à mão, sem ganho, porque os
  critérios de demanda seriam idênticos nos três.
- **Índice único com tipologia atribuída depois (escolhida)**: uma calibração
  só, uma lista só, e a tipologia sai de um cruzamento simples na saída.
- **Índice único sem tipologia**: deixaria para a GCLIM a decisão caso a caso,
  o que o Produto 2 pede explicitamente que seja entregue resolvido.

## Consequências

- Positivas: um só conjunto de pesos para validar na atividade 2.2; a lista das
  90 áreas é comparável de ponta a ponta; replicar para outra cidade não
  multiplica configurações.
- Negativas / trade-offs: o Refúgio Institucional é conceitualmente diferente
  dos outros dois, porque é resposta emergencial acionada por alerta de calor e
  não conforto cotidiano. Um índice de demanda por resposta emergencial poderia
  pesar idosos e acesso a transporte de outra forma. Como a rede de
  equipamentos públicos da PBH já está disponível, a diferença se resolve como
  cruzamento na saída, sem um segundo índice.
- Confiança: Média — a ressalva sobre o Institucional deve ser revisitada com a
  GCLIM na validação dos critérios.

## Referências

- [ADR-0010](0010-candidatos-restritos-aos-niveis-altos.md) — corte da escala de sete níveis
