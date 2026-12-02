# ADR-0016: Verificar plausibilidade contra os sítios já priorizados, não contra mortalidade

## Status

Accepted — 2026-09-22. O resultado medido foi refeito no [ADR-0021](0021-refugios-existentes-georreferenciados.md).

## Contexto

O ADR-0004 afirma que testar o índice contra a mortalidade por calor é o teste
que a Seção 9 da metodologia da GCLIM pede. Ao conferir o documento, não é.

A Seção 9 recomenda, no item ii, teste-piloto do cálculo do índice em ao menos
duas regionais administrativas, contrastando o resultado com os sítios já
priorizados de forma qualitativa, que são a Rua dos Carijós, a Avenida Olegário
Maciel e o Aglomerado da Serra. A palavra mortalidade não aparece em nenhum dos
três documentos de metodologia. SALURBAL aparece só na nota conceitual, como
contexto da parceria entre o WRI e a Drexel. A atividade 2.5 do plano de
trabalho lista o conteúdo do relatório preliminar e também não pede validação
contra desfecho de saúde.

## Decisão

A verificação de plausibilidade do índice é feita contra os sítios já
priorizados qualitativamente pela GCLIM, como a Seção 9 define. Os sítios de
referência ficam no JSON da cidade.

O dado de mortalidade por calor segue fora da soma ponderada, como o ADR-0004
decidiu, e permanece como critério de desempate e como atributo de saída e mapa
de contexto no relatório. Deixa de ser tratado como o teste que aprova ou
reprova os pesos.

O resultado medido da verificação, usando os hexágonos atravessados pelos
logradouros inteiros porque os dois refúgios implantados ainda não foram
georreferenciados:

| Sítio | Hexágonos | IPR médio | Percentil | Nível máximo | Em níveis V a VII |
| --- | --- | --- | --- | --- | --- |
| Rua dos Carijós | 5 | 0,293 | 47 | V | 60,0% |
| Avenida Olegário Maciel | 10 | 0,278 | 40 | V | 60,0% |
| Aglomerado da Serra | 104 | 0,297 | 49 | VII | 65,4% |

Os três ficam acima da média da cidade em proporção de células nos níveis
elegíveis, que é de 52%, e o Aglomerado da Serra alcança o nível máximo. Os
dois refúgios do Centro param no nível V, o que é coerente com o que o próprio
programa registra sobre si, de ter começado na região central e estar migrando
para áreas periféricas de maior vulnerabilidade social.

## Alternativas consideradas

- **Manter a mortalidade como teste de aprovação dos pesos**: levaria a rever o
  peso do calor com base num desfecho que a metodologia não pede e que é
  modelado sobre temperatura do ar do WRF, enquanto o índice usa temperatura de
  superfície do Landsat. As duas grandezas divergem em Belo Horizonte, com
  correlação de −0,131 entre elas por área de ponderação.
- **Verificar contra os sítios já priorizados (escolhida)**: é o que a Seção 9
  define, usa referência que a própria GCLIM construiu e não depende de dado de
  outra pesquisa.
- **Não fazer verificação nenhuma**: perderia o único contraste disponível
  entre o índice e o julgamento técnico acumulado do programa.

## Consequências

- Positivas: a verificação passa a testar o que a metodologia pede; o peso 0,30
  do Quadro 4 não é alterado com base num teste que o documento não prevê; o
  dado de mortalidade continua no relatório, onde agrega, que é como mapa de
  contexto.
- Negativas / trade-offs: a verificação é grosseira enquanto os dois refúgios
  não forem georreferenciados, porque usa o logradouro inteiro e não o ponto. O
  Aglomerado da Serra é polígono grande, com 104 hexágonos, então a média
  esconde variação interna. E sobra registrada, sem uso, a observação de que o
  LST absoluto não acompanha a mortalidade modelada.
- Confiança: Alta quanto ao que a metodologia pede, Média quanto ao resultado,
  que deve ser refeito com as coordenadas exatas.

## Referências

- [ADR-0004](0004-mortalidade-como-validacao.md) — a decisão de não ponderar a mortalidade permanece
