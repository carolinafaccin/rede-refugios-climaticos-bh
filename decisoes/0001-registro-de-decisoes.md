# ADR-0001: Adotar Architecture Decision Records (ADRs)

## Status

Accepted — 2026-09-21

## Decisão

Adotamos ADRs no formato **MADR light** em português, com um arquivo por
decisão em `decisoes/NNNN-titulo-kebab-case.md`. Cada ADR tem cinco seções:
Status, Contexto, Decisão, Alternativas consideradas, Consequências (com nível
de confiança), mais Referências. Ver template em
[`decisoes/_template.md`](_template.md).

### Convenções

- **Numeração** sequencial de quatro dígitos, nunca reaproveitada. O número é
  a identidade permanente da decisão.
- **Status** é um de: `Proposed` (decisão em aberto, registrada para não se
  perder), `Accepted — YYYY-MM-DD`, `Superseded by ADR-NNNN` ou
  `Deprecated — YYYY-MM-DD` (não vale mais e nada tomou o lugar).
- **ADRs nunca são editados após `Accepted`.** Se a decisão muda, escreve-se
  um novo ADR e o antigo recebe a linha `Superseded by ADR-NNNN` no Status —
  essa é a única edição permitida. O histórico é o produto.
- **ADRs retrospectivos** (decisões já tomadas antes deste registro existir)
  entram como `Accepted` com a data de redação, não com a data original.
- **Confiança Baixa/Média** sinaliza o que precisa ser revisitado — no caso
  deste projeto, tipicamente antes ou depois da validação com a GCLIM.
- **O que merece um ADR**: escolha de critério, peso, threshold, fonte de
  dado, resolução H3, ou qualquer convenção estrutural do repositório. O que
  *não* merece: detalhe de implementação que o código já explica.

## Alternativas consideradas

- **Nada formal (status quo)**: barato, mas as decisões metodológicas
  continuam em conhecimento tácito — exatamente o que quebra a replicabilidade
  do produto para outros municípios.
- **Documento único de metodologia**: vira um Mega-ADR sem histórico; não dá
  para saber quando nem por que um peso mudou.
- **MADR completo** (com `deciders`, `consulted`, `confirmation`): overhead
  alto demais para um projeto conduzido por uma pessoa.
- **MADR light, um arquivo por decisão (escolhido)**: baixo custo por decisão,
  histórico rastreável, e já é a convenção dos repositórios irmãos.

## Referências

- [Nygard, 2011 — Documenting Architecture Decisions](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
- [Zimmermann, 2022 — MADR Template Primer](https://www.ozimmer.ch/practices/2022/11/22/MADRTemplatePrimer.html)
