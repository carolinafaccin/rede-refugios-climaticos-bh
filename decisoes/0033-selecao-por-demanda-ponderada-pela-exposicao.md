# ADR-0033: Selecionar pela demanda ponderada pela exposição, não só por moradores

## Status

Accepted — 2026-10-28. Vale a partir do cenário `v3`.

## Contexto

A seleção (ADR-0018 e ADR-0022) maximiza a população residente coberta. A GCLIM achou a distribuição por regional inadequada, com o Hipercentro, região de maior fluxo da cidade, recebendo uma única área, e pediu que a cobertura incorpore pessoas em situação de rua, centralidades, densidade e fluxo de pedestres e galpões de reciclagem (item 5). Em 27/10 chegaram os 16.465 registros de abordagem de pessoas em situação de rua de janeiro a julho de 2026 (SMASDH). As centralidades e os galpões estão nos dados abertos.

## Decisão

Cada hexágono recebe uma exposição de 0 a 1, média ponderada (ADR-0029) de quatro componentes: abordagens de pessoas em situação de rua por km² (peso 1), fração em centralidade (1), fluxo, a média de comércio de rua e linhas de ônibus (1), e proximidade a galpão de reciclagem, de 1 junto ao galpão a 0 a 800 m (0,5). A seleção gulosa passa a maximizar a demanda coberta:

    demanda = moradores × (1 + beta × exposição), com beta = 1

Um hexágono de exposição máxima conta o dobro dos seus moradores. A meta de 80% e o indicador de cobertura continuam medidos em moradores. Os parâmetros ficam em `exposicao` no JSON, e a exposição vai para o GeoPackage nas colunas `expo_*`.

## Alternativas consideradas

- **Só moradores (anterior)**: põe poucas áreas onde mora pouca gente e circula muita, como o Hipercentro.
- **Demanda ponderada (escolhida)**: um parâmetro só, sem cota, e atende ao pedido de que a cobertura não dependa só da concentração da população.
- **Piso mínimo por regional**: fácil de explicar, mas é uma cota, que o ADR-0018 tirou, e o número mínimo dependeria de um levantamento que ainda não existe (item 11).
- **Esses dados só dentro do índice**: muda quais hexágonos são elegíveis, mas não muda a lógica da seleção, que continuaria guiada por moradores.

## Consequências

- Positivas: a rede vai para onde há gente na rua e circulando, sem quota arbitrária, e a cobertura em moradores segue comparável com a v2.
- Negativas / trade-offs: beta = 1 é uma escolha. O teste de sensibilidade com beta 0, 1 e 3 (cenários `v3/testes/beta0`, `v3`, `v3/testes/beta3`) muda pouco a distribuição por regional, e o Hipercentro fica com 2 áreas novas nos três. O teto ali é o espaçamento mínimo de 600 m entre refúgios (ADR-0022), a exclusão a 600 m dos dois refúgios já implantados, ambos no Hipercentro, e o número baixo de moradores. Somando os existentes, são 4 refúgios em 2,2 km², a maior densidade por km² da cidade. A equipe optou por manter a regra e mostrar essa conta, em vez de criar cota ou espaçamento menor no centro. As abordagens medem onde a equipe da SEAS encontrou as pessoas, não uma contagem completa.
- Confiança: Média.

## Referências

- `src/exposicao.py`, `src/selecao.py` (`selecionar_por_tipologia`)
