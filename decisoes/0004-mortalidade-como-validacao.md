# ADR-0004: Usar a mortalidade por calor como validação e desempate, não como peso

## Status

Accepted — 2026-09-21. Superseded by ADR-0016 quanto ao uso como verificação de
plausibilidade; a decisão de não entrar na soma ponderada permanece em vigor.

## Contexto

Existe um dado de mortalidade atribuível ao calor por área de ponderação para
Belo Horizonte, produzido pela pesquisa SALURBAL/Drexel, com fração
atribuível, exposição diferencial, vulnerabilidade diferencial e temperatura
média modelada, em três faixas etárias. Era preciso decidir se ele entra na
soma ponderada do índice.

## Decisão

A mortalidade não entra na soma ponderada. Ela é usada de três formas, na
faixa etária de 65 anos ou mais, prefixo `p65_`, que é o grupo prioritário dos
refúgios.

Primeiro como validação de plausibilidade, que é o uso mais valioso. O índice é
calculado sem a mortalidade e depois se testa se os hexágonos de prioridade
alta caem nas áreas de probabilidade alta. Se caírem, há evidência de que os
proxies capturam risco real de morte, e esse é o argumento mais forte que o
relatório pode ter. Se não caírem, os pesos precisam ser revistos. Segundo como
critério de desempate entre candidatos já selecionados e com pontuação
equivalente, preferindo os das áreas com probabilidade acima de 0,8. Terceiro
como atributo de saída e mapa de contexto.

Quatro razões sustentam a decisão. A resolução é insuficiente, porque são 68
áreas dentro do município para 331 km², contra cerca de 2.500 hexágonos, de
modo que cada área cobre perto de 38 hexágonos e o critério seria quase
constante em blocos grandes. A incerteza é alta, com mediana de 0,66 na
probabilidade posterior de a área estar acima da linha de base da cidade, e
apenas 8 áreas acima de 0,9. Há dupla contagem, porque a exposição diferencial
é modelada a partir de temperatura e a vulnerabilidade diferencial a partir de
condição socioeconômica, e as duas já entram no índice como critérios próprios.
E o recorte é metropolitano, com 174 áreas no total e só 68 dentro do
município, o que distorceria a normalização.

Soma-se a isso que a temperatura média modelada varia só 1,72 °C entre as
áreas, enquanto o LST por satélite mostra diferenças bem maiores dentro da
cidade. O dado é liso demais para discriminar.

## Alternativas consideradas

- **Entrar como critério ponderado**: trataria ruído como sinal e duplicaria
  calor e vulnerabilidade, que já são critérios próprios.
- **Validação, desempate e atributo (escolhida)**: aproveita o que o dado tem
  de mais forte, que é servir de evidência externa, e não o expõe onde ele é
  fraco.
- **Descartar o dado**: perderia a única fonte de desfecho de saúde disponível
  e o teste de plausibilidade que a Seção 9 da metodologia pede.

## Consequências

- Positivas: o relatório ganha um teste independente entre proxies e desfecho
  real; nenhuma célula é ranqueada por uma estimativa de mediana 0,66.
- Negativas / trade-offs: se a validação falhar, não há plano B pronto de
  recalibração; o desempate por probabilidade acima de 0,8 alcança poucas
  áreas.
- Confiança: Alta — as quatro razões são verificáveis no próprio dado.

## Referências

- [ADR-0011](0011-vulnerabilidade-por-componentes-materiais.md) — por que idade fica fora do índice
