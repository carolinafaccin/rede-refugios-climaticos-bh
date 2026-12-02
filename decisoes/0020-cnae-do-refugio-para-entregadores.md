# ADR-0020: Definir os CNAE da sub-seleção do refúgio para entregadores

## Status

Accepted — 2026-09-22

## Contexto

A nota conceitual prevê um refúgio modelo voltado a trabalhadores de entrega
por aplicativo. Não é uma quarta tipologia da rede, e sim um recorte de público
dentro do Refúgio Urbano, escolhido entre as áreas que o índice já selecionou.

A nota conceitual não indica códigos CNAE. A primeira lista usada neste
repositório incluía seis grupos, dois deles sem relação com o tema.

## Decisão

A concentração de trabalhadores de entrega é estimada pelo número de
estabelecimentos dos grupos abaixo num raio de 500 m, excluídos os registrados
como microempreendedor individual.

| Grupo | Descrição | Estabelecimentos em BH |
| --- | --- | --- |
| 5611 | Lanchonetes, restaurantes e similares | 20.557 |
| 5612 | Serviços ambulantes de alimentação | 3.098 |
| 5320 | Serviços de entrega rápida | 13.588 |

Três grupos da lista inicial foram retirados. O 5620, bufê e alimentação para
eventos, com 10.555 estabelecimentos, é catering de evento e não entrega por
aplicativo. O 5211, guarda-móveis, com 183, não tem relação nenhuma. O 4930,
transporte rodoviário de carga, com 15.240, é carga pesada e não entrega por
aplicativo, ainda que a ideia original de incluir hubs logísticos venha da
descrição do produto.

Os três retirados somavam 25.978 estabelecimentos, o que diluiria a
concentração e deslocaria a sub-seleção.

## Alternativas consideradas

- **Manter os seis grupos iniciais**: mais abrangente e menos preciso, com dois
  grupos sem relação com o tema.
- **Restaurantes, ambulantes e entrega rápida (escolhida)**: cobre o lugar onde
  o entregador efetivamente aguarda o pedido.
- **Incluir 4930 como hub logístico**: defensável pela descrição do produto, mas
  transporte de carga não é entrega por aplicativo e acrescentaria 15.240
  pontos concentrados em área industrial.

## Consequências

- Positivas: as dez áreas indicadas concentram de 66 a 278 estabelecimentos, e
  as quatro primeiras estão no Centro-Sul e no Hipercentro, com queda abrupta
  para a quinta colocada. O resultado é coerente com a concentração conhecida
  de entregadores na área central.
- Negativas / trade-offs: o número de restaurantes é proxy de onde o entregador
  retira o pedido, não de onde ele espera nem de onde descansa. Pontos de
  concentração informais, como praças onde entregadores se reúnem entre
  corridas, não aparecem em dado nenhum e precisariam de levantamento de campo
  ou de conversa com as plataformas.
- Confiança: Média — a lista é defensável e a concentração resultante é
  plausível, mas o proxy não foi validado com entregadores.

## Referências

- `config/cidades/belo_horizonte.json`, bloco `entregadores`
