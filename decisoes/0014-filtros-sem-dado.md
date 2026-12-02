# ADR-0014: Não aplicar os filtros de largura de passeio e de área permeável

## Status

Accepted — 2026-09-21

## Contexto

O Quadro de Análises da PBH define seis filtros de elegibilidade de sítio e
indica um dataset para cada um. Ao conferir cada dataset contra o dado real,
dois não sustentam o filtro que lhes foi atribuído.

A camada `classificacao_calcada` tem 7.011 feições e nenhuma coluna de largura.
A única coluna descritiva é `CLASSIFICACAO`, que vale TRATAMENTO PARA PEDESTRE
EM CENTRALIDADES em 7.010 das 7.011 feições. Não há como aferir o mínimo de
2,5 m.

A camada `taxa_permeabilidade_solo` tem 1.650 polígonos e traz a taxa mínima de
permeabilidade exigida pela legislação em cada zona, de 20% a 95%, com texto do
tipo "20% para terrenos com área maior que 360m²". É parâmetro urbanístico do
que se pode construir, não medida do que existe no chão. Não há como aferir o
mínimo de 40 m² de área permeável.

## Decisão

Os dois filtros não são aplicados e entram na lista de limitações do relatório,
junto com a distância mínima de bueiro e a presença de árvore adulta, que já
eram conhecidas como sem dado.

A taxa de permeabilidade da zona é levada para a saída como coluna de contexto,
sem reprovar candidato nenhum. A largura do passeio vira pedido de dado à SMMA.

Quatro dos seis filtros do Quadro de Análises seguem aplicáveis. A declividade
usa `DECLIVIDADE_PERCENTUAL` em 1,4 milhão de trechos, com 31,6% deles dentro
do limite de 8%. O veto por risco está no ADR-0013. As redes de água e elétrica
usam os indicadores `IND_RDAGU` e `IND_RE`, filtrados pelos trechos com rede.

## Alternativas consideradas

- **Proxy pela largura do logradouro**: `trecho_logradouro.LARGURA` existe, com
  mediana de 11,3 m em 55 mil trechos, mas é a caixa da via e não o passeio.
  Transformar largura de via em largura de calçada exigiria supor a proporção
  entre leito carroçável e passeio, que varia por classe viária e por época de
  implantação. Seria inventar um número.
- **Taxa de permeabilidade como filtro de zona**: reprovaria candidatos em
  zonas de taxa exigida baixa, mas mudaria o sentido do critério, que passaria
  a filtrar zoneamento e não sítio.
- **NDVI como proxy de área permeável**: barato, e o NDVI já é critério da
  Etapa A com peso 0,15, então reapareceria como filtro e contaria duas vezes.
- **Declarar sem dado (escolhida)**: não aplica filtro que o dado não sustenta
  e deixa a lacuna explícita para a validação de sítio em campo.

## Consequências

- Positivas: nenhum candidato é aprovado ou reprovado por um número inventado;
  a lacuna fica registrada e vira pedido concreto à SMMA.
- Negativas / trade-offs: dois dos seis filtros do Quadro de Análises não são
  aplicados, então a elegibilidade entregue é parcial e a Etapa 2 de validação
  de sítio em campo passa a ser indispensável, não opcional. Candidatos em
  passeio estreito ou totalmente impermeabilizado podem chegar à lista final.
- Confiança: Alta quanto ao diagnóstico dos datasets, que é verificável.
