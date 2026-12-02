# ADR-0010: Gerar candidatos apenas nos níveis V a VII da escala de sete níveis

## Status

Accepted — 2026-09-21

## Contexto

A Seção 5.6 da metodologia propõe classificar o território numa escala ordinal
comum de sete níveis, de não recomendado a prioridade máxima. A Etapa 1 do
fluxo de aplicação manda selecionar as unidades classificadas nos níveis V a
VII e identificar sítios públicos elegíveis dentro delas. Era preciso decidir
como essa escala se relaciona com a lista de 90 áreas.

## Decisão

O Índice de Prioridade Territorial é classificado em sete níveis por quebras
naturais de Jenks, que a metodologia indica como preferível quando a
distribuição é assimétrica. Os pontos candidatos da Etapa B são gerados apenas
dentro dos hexágonos classificados nos níveis V, VI e VII. Dentro desse
conjunto o ranqueamento é livre, pela pontuação do candidato.

Os parâmetros ficam em `metas.niveis_prioridade` e `metas.niveis_elegiveis`.

## Alternativas consideradas

- **Escala só como atributo descritivo**: as 90 seriam simplesmente as de maior
  pontuação e os sete níveis entrariam como coluna de saída. Mais simples, mas
  ignora o corte que a Etapa 1 da metodologia define.
- **Restringir candidatos aos níveis V a VII (escolhida)**: é o que a
  metodologia descreve literalmente, e reduz muito o custo dos filtros físicos,
  que rodam sobre camadas grandes.
- **Cota por nível**: garantiria representação dos três níveis altos, mas é
  mais uma regra a justificar na validação, sem ganho claro.

## Consequências

- Positivas: fidelidade ao fluxo da metodologia; os filtros de elegibilidade,
  que percorrem 1,4 milhão de trechos de declividade, rodam sobre uma fração do
  território; a escala de sete níveis passa a ter função e não só nome.
- Negativas / trade-offs: se as quebras de Jenks deixarem poucos hexágonos nos
  níveis altos, pode não haver candidatos elegíveis suficientes para as 90
  áreas, e o corte terá de ser afrouxado para o nível IV. É preciso conferir a
  contagem antes de seguir.
- Confiança: Média — depende de quantos hexágonos caem nos níveis altos, que só
  se sabe depois de rodar.
