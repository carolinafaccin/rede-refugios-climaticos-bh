# ADR-0013: Restringir o veto por risco a escorregamento e inundação

## Status

Accepted — 2026-09-21

## Contexto

O Quadro de Análises da PBH manda excluir qualquer ponto em área de risco, e a
Seção 5.5.1 da metodologia trata o risco geotécnico como veto obrigatório,
especificando zona de risco alto ou muito alto não mitigado.

A camada `area_risco_geologico` tem 665 polígonos e nenhuma coluna de
severidade. Não há como distinguir risco alto de risco baixo. Ela também
mistura cinco categorias muito diferentes, medidas contra os 331,2 km² do
município.

| Tipo | Polígonos | Área do município |
| --- | --- | --- |
| Contaminação do lençol freático | 7 | 41,3% |
| Associado a escavações | 46 | 24,2% |
| Escorregamento | 152 | 8,9% |
| Erosão e assoreamento | 98 | 8,7% |
| Inundações | 362 | 2,8% |
| União de todos | 665 | 54,0% |

## Decisão

O veto exclui apenas os polígonos de risco de escorregamento e de risco de
inundações, que somam 514 feições e 11,7% do município. A lista de tipos fica
no JSON da cidade.

Vetar as cinco categorias eliminaria 54% de Belo Horizonte, porque os dois
maiores tipos são zonas geológicas regulatórias e não risco de sítio. Sete
polígonos de contaminação de lençol freático cobrem sozinhos 41% da cidade, o
que descreve proteção de aquífero e não perigo para quem senta num banco à
sombra.

Pesou também o efeito sobre vilas e favelas. A área de vila e favela sobreposta
a algum polígono de risco é de 66,1%, contra 25,6% no recorte escolhido. Vetar
tudo removeria justamente os territórios para onde o programa pretende
expandir, esvaziando a decisão registrada no ADR-0005.

O recorte escolhido é também o que a decisão sobre vilas e favelas nomeia, que
é risco geotécnico e de inundação.

## Alternativas consideradas

- **Todos os 665 polígonos**: leitura literal do Quadro de Análises, e
  inviabiliza a seleção ao vetar metade da cidade e dois terços das vilas e
  favelas por zoneamento geológico.
- **Todos menos lençol freático**: ainda veta cerca de 40% do município,
  mantendo a camada de escavações, que também é regulatória.
- **Escorregamento, inundação e erosão**: cerca de 20% do município. Erosão e
  assoreamento também é risco geotécnico de sítio, mas dobraria a área vetada.
- **Escorregamento e inundação (escolhida)**: é risco de sítio, é o que a
  decisão sobre vilas e favelas nomeia, e preserva um universo de candidatos
  utilizável.

## Consequências

- Positivas: o veto atinge risco de sítio e não zoneamento; vilas e favelas
  continuam elegíveis; o parâmetro é uma lista no JSON, fácil de rever com a
  Defesa Civil.
- Negativas / trade-offs: sem coluna de severidade, o veto trata risco baixo e
  muito alto do mesmo jeito, o que é conservador dentro dos dois tipos
  escolhidos e permissivo fora deles. Erosão, assoreamento e escavação ficam de
  fora do veto e precisam ser conferidos na validação de sítio em campo. As
  cartas de risco da Defesa Civil, que a metodologia cita, não estão no
  catálogo aberto e devem ser solicitadas.
- Confiança: Média — o recorte é defensável, mas a ausência de severidade é uma
  limitação real a declarar no relatório.

## Referências

- [ADR-0005](0005-vilas-e-favelas-automatizar-e-declarar.md)
