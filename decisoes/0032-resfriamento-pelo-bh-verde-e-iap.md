# ADR-0032: Usar o BH Verde da GCLIM e as áreas protegidas como infraestrutura de resfriamento

## Status

Accepted — 2026-10-28. Vale a partir do cenário `v3`.

## Contexto

O critério de distância ao resfriamento usava os parques municipais e o recorte aberto do BH Verde (só praças e parques), mais os dois refúgios existentes. A GCLIM pediu a base interna do BH Verde, com os itens da vistoria, e o Índice de Áreas Protegidas e a área vegetada por habitante (item 3d). Em 27/10 chegaram o BH Verde (1.994 áreas verdes públicas: ELUP, parque, praça e unidade de preservação, com água, invasão, pessoas em situação de vulnerabilidade social e depredação nas áreas vistoriadas) e as camadas do IAP (de referência e o total por regional). O campo de bebedouro citado no e-mail não veio na base.

## Decisão

A infraestrutura de resfriamento passa a ser: as áreas do BH Verde com essas quatro destinações e pelo menos 1.000 m², os parques municipais, as unidades da FPMZB e as unidades de conservação das camadas de referência do IAP, e os dois refúgios existentes. As mesmas áreas do BH Verde e os parques são os candidatos a refúgio verde e definem a tipologia Verde quando o candidato está dentro delas.

Os itens da vistoria não mudam o índice nem a ordem da seleção. Eles vão para cada área selecionada que está dentro (ou a até 30 m) de uma área vistoriada, nas colunas `vistoria_*`, para orientar a vistoria em campo: a GCLIM os descreveu como o nível de enfrentamento de cada local. O IAP por regional e a área vegetada por habitante, valores por regional, não entram como componente: as áreas protegidas entram pelos seus polígonos, e a área vegetada entra célula a célula na cobertura vegetal (ADR-0030).

## Alternativas consideradas

- **Recorte aberto do BH Verde (anterior)**: deixa de fora ELUPs e unidades de preservação.
- **BH Verde da GCLIM e polígonos do IAP (escolhida)**: usa a base que a prefeitura considera completa.
- **Penalizar no índice as áreas com depredação ou pessoas em situação de rua**: tiraria refúgio justamente de onde a população em situação de rua está, o que vai contra o pedido do item 5.

## Consequências

- Positivas: a distância ao resfriamento usa as áreas verdes públicas que a prefeitura reconhece, e cada refúgio verde chega à vistoria com o que já se sabe dele.
- Negativas / trade-offs: áreas com menos de 1.000 m² (boa parte das ELUPs) ficam de fora; só 1.297 das 1.994 áreas têm vistoria realizada.
- Confiança: Alta.

## Referências

- [ADR-0023](0023-saturar-distancia-ao-resfriamento-em-800m.md), `src/indicadores/resfriamento.py`
