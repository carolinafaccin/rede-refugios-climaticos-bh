# ADR-0005: Automatizar o que tem dado em vilas e favelas e declarar o resto

## Status

Accepted — 2026-09-21

## Contexto

A Seção 5.5 da metodologia da GCLIM propõe uma trilha qualitativa própria para
vilas, favelas, ocupações e quilombos, com três filtros de veto aplicados antes
de qualquer hierarquização. São o critério fundiário e de segurança de posse, o
critério de risco geotécnico e ambiental, e o critério de direito à permanência
contra remoção. Boa parte da trilha depende de levantamento de campo e de
escuta comunitária, que não serão feitos neste trabalho.

## Decisão

Automatizamos o que tem dado e declaramos o que não tem.

Entram no pipeline o veto por risco geotécnico e de inundação, a identificação
do território pelas camadas `vila_favela` e `ocupacao_loteamento_irregular` da
PBH e pela base de favelas e comunidades urbanas do IBGE, e o uso de percurso
real de caminhada em vez de distância euclidiana.

Ficam de fora, declarados como limitação no relatório, o litígio fundiário
ativo, a governança comunitária e a salvaguarda antirremoção. Não existe
dataset para nenhum dos três. A metodologia trata os dois primeiros como veto
obrigatório, então omiti-los em silêncio invalidaria o resultado.

Os candidatos em vila, favela ou ocupação recebem na saída a coluna
`requer_validacao_comunitaria` marcada como verdadeira, e o relatório registra
que a hierarquização nesses territórios é preliminar até passar pela associação
de moradores e pelo grupo de trabalho do Projeto Nossa Vila.

## Alternativas consideradas

- **Aplicar o índice igual em todo o território**: reproduziria na priorização
  o viés que a Seção 5.1 da metodologia identifica, já que a malha viária é
  irregular e o cadastro é incompleto nesses territórios.
- **Excluir vilas e favelas da análise até haver campo**: contraria o objetivo
  declarado do programa de expandir para vilas e favelas.
- **Automatizar o possível e declarar o resto (escolhida)**: entrega uma lista
  utilizável sem fingir que os vetos obrigatórios foram aplicados.

## Consequências

- Positivas: os territórios informais entram na lista; a marcação deixa
  explícito onde a validação comunitária é condição de elegibilidade.
- Negativas / trade-offs: dois dos três vetos obrigatórios da metodologia não
  são aplicados, então a ordenação nesses territórios não é final; existe risco
  de apontar um sítio em litígio ou sob pressão de remoção.
- Confiança: Média — depende de escuta que ainda não aconteceu.

## Referências

- [ADR-0013](0013-veto-restrito-a-escorregamento-e-inundacao.md) — recorte do veto por risco
