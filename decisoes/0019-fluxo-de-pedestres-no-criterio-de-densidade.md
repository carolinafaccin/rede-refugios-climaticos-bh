# ADR-0019: Completar o critério de densidade com fluxo de pedestres

## Status

Accepted — 2026-09-22

## Contexto

O critério do Quadro 4 é "Densidade populacional **/ fluxo de pedestres**", com
fonte "Censo Demográfico 2022 (IBGE, 2023); contagens de fluxo em eixos
comerciais, onde disponíveis". Apenas a metade do Censo estava implementada.

O efeito é sistemático e concentrado na região central. O Hipercentro tem 6.484
moradores por km², abaixo da mediana do município, e concentra o maior fluxo de
pedestres da cidade. Medido só por moradia, ele não pontua.

Não há contagem de fluxo publicada pela prefeitura. O estudo da GEASU mapeou
concentração de pedestres no hipercentro, mas de forma qualitativa, por trecho
de via e apenas naquele recorte.

Vale registrar que o modelo de Lisboa, do qual o Quadro 4 é adaptado, usa
"População residente" com peso de 20% e **nenhum** componente de fluxo. O fluxo
foi acrescentado pela GCLIM ao adaptar o modelo, e o peso do critério foi
reduzido de 20% para 10%.

## Decisão

O critério passa a combinar três medidas, todas normalizadas de 0 a 1 antes de
somar, com pesos em `densidade.pesos`.

| Componente | Peso interno | O que mede |
| --- | --- | --- |
| População residente por km² | 0,50 | quem mora |
| Estabelecimentos de varejo, alimentação e serviços pessoais | 0,25 | fluxo de destino |
| Linhas de ônibus distintas cruzando a célula | 0,25 | fluxo de passagem |

Estabelecimentos registrados como microempreendedor individual ficam de fora,
porque costumam usar o endereço de moradia. Incluí-los eleva a correlação do
proxy com a densidade residencial de 0,599 para 0,803, ou seja, faz o indicador
repetir o sinal que a outra metade do critério já mede.

Os dois proxies de fluxo se correlacionam 0,598 entre si, o que confirma que
medem coisas distintas e justifica manter os dois.

**A repartição interna de 0,50, 0,25 e 0,25 não consta de nenhum documento.** A
metodologia define o peso do critério e as fontes, mas não como combiná-las. É
escolha deste cálculo e precisa de validação.

## Alternativas consideradas

- **Só população residente, como Lisboa**: fiel ao modelo de origem, e deixa a
  região central sistematicamente subavaliada, contrariando o próprio texto do
  Quadro 4.
- **0,50 para moradia e 0,25 para cada proxy (escolhida)**: dá metade do peso à
  fonte nomeada em primeiro lugar e metade ao fluxo, que o Quadro 4 qualifica
  como "onde disponíveis".
- **Dois terços para moradia**: mais conservador, coerente com o fluxo ser
  fonte secundária no texto.
- **Um terço para cada**: dá dois terços ao fluxo, o que inverte a ordem de
  importância que o Quadro 4 sugere.

A sensibilidade foi medida. Entre cenários vizinhos, de 92% a 94% das 200
células de maior pontuação coincidem, então a repartição interna é decisão de
baixo impacto. A decisão de peso real é incluir ou não o fluxo: entre não
incluir e a escolhida, 165 das 200 coincidem.

## Consequências

- Positivas: a verificação de plausibilidade melhorou de forma marcada. A Rua
  dos Carijós passou do percentil 47,1 para 71,8, com todos os seus hexágonos
  em níveis elegíveis, e a Avenida Olegário Maciel do percentil 39,8 para 53,8,
  alcançando o nível VI. Os dois refúgios foram escolhidos pela prefeitura a
  partir de um estudo que mapeou concentração de pedestres, então o índice
  converge com o julgamento técnico do programa quando mede a mesma coisa.
- Negativas / trade-offs: os dois proxies são substitutos de uma contagem que
  não existe, e nenhum foi validado contra contagem real. Incluir fluxo tira a
  região central do fundo do ranking mas não a leva ao topo, porque ela também
  pontua baixo em vulnerabilidade e em distância ao resfriamento, que somam 0,40
  de peso.
- Confiança: Alta quanto a incluir fluxo; Baixa quanto à repartição interna, que
  é invenção e deve ser revista com a GCLIM.
