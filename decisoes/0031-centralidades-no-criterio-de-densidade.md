# ADR-0031: Incluir as centralidades no critério de densidade e fluxo

## Status

Accepted — 2026-10-28. Vale a partir do cenário `v3`.

## Contexto

A GCLIM pediu para manter Censo, comércio de rua e linhas de ônibus no critério de densidade e fluxo de pedestres e incluir as centralidades, pela concentração de pessoas e de fluxo (item 4). No e-mail de 27/10 ela indicou as três camadas: centralidade regional (manchas `CR` da camada de zoneamento da Lei 11.181/2019), centralidade local (`central_local`, Lei 11.181/2019) e perímetros do Programa Perto de Casa. Na reunião, pediu que as centralidades pesassem mais.

## Decisão

Novo componente `centralidades`: fração da área da célula dentro da união das três camadas. Com a regra do ADR-0029, ele vale 1, o mesmo que a densidade residencial, e o dobro de cada metade do fluxo (comércio de rua e linhas de ônibus, 0,5 cada). Assim o critério fica dividido igualmente entre moradia, centralidade e fluxo. O mesmo componente entra na exposição usada pela seleção (ADR-0033).

## Alternativas consideradas

- **Sem centralidades (anterior)**: não atende ao pedido.
- **Centralidade como componente de peso 1 (escolhida)**: é o "peso maior" pedido sem passar a dominar o critério.
- **Só a centralidade regional**: tinha sido cogitada na reunião enquanto a camada local não aparecia, mas a local está nos dados abertos.

## Consequências

- Positivas: as centralidades da prefeitura passam a puxar o índice, e o Hipercentro e os corredores comerciais ganham peso.
- Negativas / trade-offs: os perímetros do Perto de Casa mais recentes são de obra e projeto, muito pequenos (0,002 km² a 0,016 km²), e pesam pouco.
- Confiança: Alta.

## Referências

- [ADR-0019](0019-fluxo-de-pedestres-no-criterio-de-densidade.md), `src/indicadores/densidade.py`
