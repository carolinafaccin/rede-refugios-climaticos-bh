# ADR-0027: Medir a vulnerabilidade com IVS-BH, IQVU-BH e saneamento do Censo 2022

## Status

Accepted — 2026-10-19. Vale a partir do cenário `v3`.

## Contexto

Até a v2, a vulnerabilidade era a média de quatro componentes do Censo 2022 (renda, moradia precária, analfabetismo e saneamento). No parecer de 16/10/2026 (item 3b), a GCLIM disse que essa base não representa a vulnerabilidade real das regionais e pediu para substituí-la pelo Índice de Vulnerabilidade da Saúde (IVS-BH), cruzado com o Índice de Qualidade de Vida Urbana (IQVU-BH) e com o saneamento do Censo 2022. O critério anterior também era achatado: mediana de 0,06 depois da normalização.

As versões abertas mais recentes são o IVS-BH de 2012, em quatro classes por setor censitário de 2010, e o IQVU-BH de 2016 (série nova), por Unidade de Planejamento. O IVS do Ipea (vulnerabilidade social) foi conferido e não é mais recente: na escala de UDH só existe para 2000 e 2010.

## Decisão

O critério passa a ser a média simples de três componentes de 0 a 1:

- **IVS-BH**: Baixo 0, Médio 1/3, Elevado 2/3, Muito Elevado 1; "Não Avaliado" fica sem valor.
- **IQVU-BH 2016**, invertido: 1 menos o IQVU normalizado, porque qualidade de vida alta é vulnerabilidade baixa.
- **Saneamento**: o mesmo componente de infraestrutura de saneamento do método anterior, winsorizado em 1% e 99%.

IVS e IQVU vão para o hexágono por média ponderada pela área de cada polígono na célula, porque setores de 2010 e UPs não batem com a ponte do Censo 2022. Célula sem um dos componentes usa a média dos outros dois. O método fica em `vulnerabilidade.metodo` e o anterior continua disponível como `censo`.

## Alternativas consideradas

- **Quatro componentes do Censo (anterior)**: dados de 2022, mas a GCLIM não reconhece neles a vulnerabilidade das regionais.
- **IVS-BH, IQVU-BH e saneamento com pesos iguais (escolhida)**: é a composição pedida, e cada componente traz um olhar diferente (saúde, qualidade de vida urbana, infraestrutura).
- **Só o IVS-BH**: o mais próximo do uso da SMS, mas em quatro classes, com pouca variação dentro de cada uma.

## Consequências

- Positivas: o critério usa os índices da própria prefeitura, e a mediana sobe de 0,06 para 0,27, então o peso de 0,25 volta a valer. Os componentes têm correlação de 0,39 a 0,62.
- Negativas / trade-offs: IVS e IQVU são antigos (2012 sobre o Censo 2010, e 2016). A média por área ignora onde estão os domicílios dentro do setor ou da UP.
- Confiança: Média — composição pedida pela GCLIM, mas com bases defasadas; trocar por versões mais novas assim que existirem.

## Referências

- `src/indicadores/vulnerabilidade.py`
