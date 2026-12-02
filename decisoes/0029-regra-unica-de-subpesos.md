# ADR-0029: Usar uma regra só para os pesos dos componentes de cada critério

## Status

Accepted — 2026-10-28. Vale a partir do cenário `v3`.

## Contexto

Com as bases enviadas pela GCLIM em 27/10/2026, quatro critérios e a exposição passam a ter mais de um componente. A GCLIM pediu peso menor para os dados defasados ou incompletos (IVS-BH de 2012, inventário e Arvorômetro, área vegetada pública e privada, galpões de reciclagem), e na reunião de 27/10 as duas equipes concordaram que muitos pesos diferentes dentro de cada critério deixariam o método difícil de explicar. Não houve consulta estruturada a especialistas, o que tiraria a base de uma ponderação por AHP.

## Decisão

Uma regra única: componente principal vale 1, e componente que a GCLIM apontou como defasado ou incompleto vale 0,5. Cada componente vai a 0 a 1 por min-max winsorizado nos percentis 1 e 99, e o critério é a média ponderada dos componentes. Célula sem valor num componente fica com a média dos que tem. A exceção é a densidade, em que comércio de rua e linhas de ônibus seguem valendo metade cada, como no ADR-0019, porque juntos são o fluxo. Os pesos ficam em `pesos_componentes` de cada bloco do JSON e o apoio comum em `src/indicadores/componentes.py`.

## Alternativas consideradas

- **Pesos iguais**: mais simples, mas ignora o pedido da GCLIM de pesar menos os dados defasados.
- **Regra única de 1 e 0,5 (escolhida)**: cabe numa frase e trata todos os dados fracos do mesmo jeito.
- **AHP**: mais formal, mas sem painel de especialistas os julgamentos par a par seriam da própria equipe, e o resultado seria mais difícil de explicar.

## Consequências

- Positivas: o documento explica todos os subpesos de uma vez, e qualquer componente sai do cálculo com peso 0, o que facilita testes como o do IVS.
- Negativas / trade-offs: 0,5 é uma convenção, não uma medida da qualidade de cada base.
- Confiança: Média.

## Referências

- [ADR-0019](0019-fluxo-de-pedestres-no-criterio-de-densidade.md)
