# ADR-0021: Georreferenciar os dois refúgios existentes e refazer a plausibilidade

## Status

Accepted — 2026-09-23

## Contexto

O ADR-0016 mediu a plausibilidade do índice sobre os hexágonos atravessados pelo logradouro inteiro, porque os dois refúgios implantados não tinham coordenada. Os endereços completos, Rua dos Carijós, 679 e Avenida Olegário Maciel, 742, passaram a constar. O cadastro de endereços da PBH (`endereco.gpkg`, um ponto por número de imóvel) devolve exatamente um ponto para cada um.

Os refúgios não servem só à verificação. A lista `resfriamento.refugios_existentes` também alimenta o critério de distância ao resfriamento, com peso 0,15, e a exclusão de candidatos a menos de 600 m de um refúgio existente.

## Decisão

As coordenadas entram em `resfriamento.refugios_existentes`, com nome, longitude e latitude, e passam a valer para o critério de distância, para a exclusão de candidatos e para a verificação de plausibilidade. A verificação mede o hexágono que contém o ponto exato e a vizinhança de um anel (7 hexágonos), em vez do logradouro inteiro. O Aglomerado da Serra sai da comparação porque ainda não foi implementado. `metas.sitios_de_referencia` deixa de existir.

O pipeline foi refeito de `demanda` em diante, e as figuras, o alcance e a curva de cobertura foram regenerados.

## Resultado

| Refúgio | Hexágono | IPR | Nível | Percentil | Anel em V a VII | Nível máx. no anel |
| --- | --- | --- | --- | --- | --- | --- |
| Rua dos Carijós, 679 | 89a88cdb38fffff | 0,349 | V | 82,2 | 100% | VI |
| Av. Olegário Maciel, 742 | 89a88cdb387ffff | 0,381 | VI | 94,1 | 100% | VI |

Média do município em níveis V a VII: 54,9% (1.603 de 2.922 hexágonos).

Só com densidade residencial, sem o fluxo de pedestres do ADR-0019, os percentis seriam 57,4 e 70,4, ambos no nível V, com 71,4% do anel em V a VII. O ganho atribuído ao fluxo se mantém, mais moderado do que o registrado com o logradouro inteiro.

A comparação é conservadora. Com os refúgios contados no critério de distância, o hexágono onde cada um está perde pontuação. Sem eles no critério, os percentis seriam 85,0 e 94,9.

Efeito sobre o restante do cálculo:

| Medida | Antes | Depois |
| --- | --- | --- |
| Hexágonos nos níveis V a VII | 1.603 | 1.603, sem nenhum hexágono mudando de nível |
| Pontos candidatos | 30.485 | 30.208, por exclusão a menos de 600 m dos refúgios |
| Candidatos elegíveis | 14.339 | 14.123 |
| Hexágonos com candidato elegível | 1.493 | 1.484 |
| Declividade até 8% | 15.783 de 30.485 | 15.513 de 30.208 |
| Rede de água a menos de 100 m | 30.244 de 30.485 | 29.967 de 30.208 |
| Rede elétrica a menos de 50 m | 29.864 de 30.485 | 29.588 de 30.208 |
| Fora de área de risco | 27.375 de 30.485 | 27.152 de 30.208 |
| Áreas selecionadas | 90 | 90, com 88 pontos idênticos e 2 trocados |
| Tipologia (Urbano, Institucional, Verde) | 64, 21, 5 | 65, 20, 5 |
| População a até 800 m de caminhada | 55,97% | 56,0% |
| Primeira unidade que alcança 80% | 168 | 168 (80,1%; com 167 são 79,9%) |
| Teto de cobertura nos níveis V a VII | 95,7% com 396 | 95,6% com 394 |

## Alternativas consideradas

- **Manter o logradouro inteiro**: não precisaria de dado novo, mas dilui o resultado. A média do logradouro mistura hexágonos de nível baixo com o do refúgio.
- **Só o hexágono do ponto**: é o mais fiel ao local, mas sensível a um ponto perto da borda da célula, de cerca de 350 m de lado. Por isso se reporta também o anel.
- **Ponto exato mais anel de um hexágono (escolhida)**: usa a coordenada real e mostra que o resultado não depende de a célula ter sido a vizinha.

## Consequências

- Positivas: a verificação usa o ponto do refúgio, como o ADR-0016 previa que se faria; os dois refúgios passam a entrar no critério de distância e na exclusão de candidatos, como a metodologia manda; a conclusão da Etapa A não muda.
- Negativas / trade-offs: dois refúgios não bastam para dizer que o índice acerta, é um contraste de plausibilidade com n = 2. A verificação segue sem o Aglomerado da Serra.
- Confiança: Alta quanto às coordenadas, que vêm do cadastro oficial de endereços; Média quanto ao que dois pontos provam sobre o índice.

## Referências

- [ADR-0016](0016-plausibilidade-contra-sitios-ja-priorizados.md), [ADR-0019](0019-fluxo-de-pedestres-no-criterio-de-densidade.md)
- Cadastro de endereços da PBH, `endereco.gpkg`, IDEND 08124300679 e 04969900742
