# ADR-0007: Manter LST e NDVI como critérios separados, com os pesos propostos

## Status

Accepted — 2026-09-21

## Contexto

O índice pesa a intensidade da ilha de calor em 0,30, medida por temperatura de
superfície, e a cobertura arbórea em 0,15, medida por NDVI. Os dois derivam do
mesmo sensor e descrevem em parte o mesmo fenômeno físico. O projeto do índice
de injustiça climática descartou o NDVI por esse motivo, no ADR-0031 daquele
repositório.

A correlação medida entre `temp_media_solo` e `ndvi_mean` nas células de Belo
Horizonte é de −0,681 por Pearson e −0,673 por Spearman, sobre 2.525 células.

## Decisão

Mantemos os dois critérios separados, com os pesos 0,30 e 0,15 propostos no
Quadro 4 da metodologia da GCLIM, e declaramos a redundância como limitação no
relatório.

A consequência prática da escolha foi medida. Contra a alternativa de usar só o
LST com peso 0,45, a correlação de posto entre os dois índices é de 0,980 e 75
das 90 células de maior pontuação coincidem. Contra a alternativa de fundir os
dois num critério único de peso 0,45, a correlação de posto é de 0,991 e 78 das
90 coincidem. A escolha muda cerca de 15 das 90 células, o que é um efeito real
mas modesto.

Diante de um efeito pequeno, pesou manter a proposta da própria prefeitura, o
que facilita a validação na atividade 2.2, e preservar a leitura de cobertura
arbórea, que é justamente o que o Refúgio Verde vai atacar.

## Alternativas consideradas

- **Fundir num critério único de calor e sombra, peso 0,45**: elimina a dupla
  contagem sem perder o sinal de sombra, mas foge do quadro que a GCLIM propôs
  e muda pouco o resultado.
- **Usar só o LST com peso 0,45**: o mais limpo estatisticamente, e o caminho
  já adotado pelo índice de injustiça climática, mas perde a leitura de
  cobertura arbórea.
- **Manter os dois com 0,30 e 0,15 (escolhida)**: fidelidade ao Quadro 4, com a
  redundância medida e declarada.

## Consequências

- Positivas: os pesos levados à validação são os que a GCLIM propôs; a
  cobertura arbórea segue visível como critério próprio.
- Negativas / trade-offs: o mesmo fenômeno físico entra duas vezes e o peso
  efetivo do calor no índice é maior que os 0,30 nominais.
- Confiança: Média — a decisão deve ser reaberta se a GCLIM preferir separar os
  dois sinais na atividade 2.2.

## Referências

