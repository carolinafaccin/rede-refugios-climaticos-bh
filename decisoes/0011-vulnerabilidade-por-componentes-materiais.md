# ADR-0011: Compor a vulnerabilidade socioclimática com quatro indicadores materiais do Censo

## Status

Accepted — 2026-09-21

## Contexto

O Quadro 4 da metodologia dá à vulnerabilidade socioclimática o peso 0,25 e
indica como fonte o mapeamento de vulnerabilidade climática do ICLEI de 2024 e
a análise de vulnerabilidade a dengue de 2030 da SMMA. Nenhum dos dois foi
recebido. O catálogo da PBH publica só uma página HTML, sem arquivo, e os dados
seguem pendentes de solicitação à SMMA.

É preciso um proxy a partir do Censo 2022, que é a única fonte com granularidade
intramunicipal disponível.

## Decisão

A vulnerabilidade é a média de quatro componentes materiais do Censo 2022, na
definição já validada e testada pelo índice de injustiça climática no ADR-0018
daquele repositório. São renda do responsável pelo domicílio, invertida e com
teto de dois salários mínimos, percentual de domicílios com alguma inadequação
habitacional, percentual de pessoas de 15 anos ou mais não alfabetizadas, e
percentual de domicílios sem coleta de esgoto, sem abastecimento de água ou sem
coleta de lixo.

Cada componente é normalizado de 0 a 1 antes da média, para que nenhum domine
por estar numa escala maior que os outros. Os quatro são percentuais ou médias,
portanto variáveis intensivas, e chegam à célula por média ponderada por
domicílios.

Estrutura etária fica deliberadamente fora. Incluir o percentual de idosos
tornaria circular o teste de plausibilidade contra a mortalidade por calor na
faixa de 65 anos ou mais, que é a evidência externa mais forte que o relatório
pode apresentar. O índice precisa ser construído sem idade para que a
coincidência com a mortalidade de idosos signifique alguma coisa.

## Alternativas consideradas

- **Quatro componentes materiais (escolhida)**: definição já validada em
  repositório irmão, cobre renda, moradia, educação e saneamento, e preserva a
  independência da validação.
- **Acrescentar idosos de 60 anos ou mais**: alinharia o índice ao público-alvo
  declarado do programa, ao custo de enfraquecer a validação.
- **Acrescentar idosos e crianças**: cobriria os dois extremos etários
  sensíveis ao calor, com o mesmo problema de circularidade e mais uma variável
  a justificar.
- **Só renda**: o mais simples de explicar, mas reduz vulnerabilidade a uma
  dimensão e descarta moradia e saneamento.

## Consequências

- Positivas: reaproveita definição testada, sem reescrever fórmula; mantém a
  validação contra a mortalidade como evidência independente; substituível pelo
  dado do ICLEI quando ele chegar, trocando o bloco `vulnerabilidade` do JSON.
- Negativas / trade-offs: os quatro indicadores foram calibrados para um índice
  nacional, em que a amplitude entre municípios brasileiros é enorme. Dentro de
  uma capital relativamente rica eles tendem a ficar concentrados perto de
  zero, o que reduz o poder de discriminação do critério de maior peso social
  do índice. Isso precisa ser medido na distribuição observada e registrado no
  relatório.
- Confiança: Média — o proxy é provisório e a concentração perto de zero é um
  risco conhecido a verificar.

## Referências

- [ADR-0004](0004-mortalidade-como-validacao.md) — por que a validação precisa ser independente
