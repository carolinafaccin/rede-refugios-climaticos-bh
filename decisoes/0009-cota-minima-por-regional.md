# ADR-0009: Reservar cinco das 90 áreas para cada uma das dez regionais

## Status

Superseded by ADR-0018 — 2026-09-22. Originalmente Accepted — 2026-09-21.

## Contexto

Sem cota, a lista das 90 áreas pode concentrar tudo nas regionais de maior
calor e vulnerabilidade, deixando regionais inteiras sem nenhum refúgio. O
plano de trabalho fala em nove regionais administrativas.

A camada `regiao_administrativa` da PBH tem dez feições, que são as nove
regionais clássicas mais HIPERCENTRO. A metodologia não fixa nenhuma cota
numérica, mas nomeia Norte, Nordeste, Venda Nova e Barreiro como prioritárias,
e registra que Norte tem 4,2 m² de verde por habitante, Barreiro 5,1 e Venda
Nova 5,8, todas abaixo do mínimo recomendado.

## Decisão

Cada uma das dez regionais recebe no mínimo cinco das 90 áreas. São 50 lugares
por cota e 40 pelo mérito do índice.

Hipercentro é tratada como regional própria, que é o que a base da própria
prefeitura diz. O parâmetro fica em `metas.cota_minima_por_regional`.

A cota é um piso, não um teto. As regionais que a metodologia nomeia como
prioritárias devem receber mais que cinco pelo próprio índice, já que são as de
maior calor e menor cobertura vegetal. Verificar se isso de fato acontece é um
dos testes de plausibilidade do relatório.

## Alternativas consideradas

- **Dez por regional**: distribuição perfeitamente igual, que esgotaria as 90
  vagas e faria o índice deixar de decidir qualquer coisa.
- **Cinco por regional, nas dez (escolhida)**: assegura presença em toda a
  cidade e deixa quase metade da lista para o mérito.
- **Quatro por regional**: preservaria a proporção de metade e metade entre
  cota e mérito, com piso mais frouxo.
- **Cota proporcional à população ou à população vulnerável**: mais defensável
  em princípio, mas acrescenta um parâmetro derivado a justificar na validação,
  e o índice já carrega vulnerabilidade e densidade.

## Consequências

- Positivas: nenhuma regional fica zerada; a regra é simples de explicar à
  SMMA; o teste de plausibilidade fica claro.
- Negativas / trade-offs: se o índice indicar que uma regional tem demanda
  muito baixa, cinco refúgios ali são cinco a menos onde a demanda é alta; a
  cota consome 50 das 90 vagas.
- Confiança: Média — o número cinco é ponto de partida, pendente da validação
  na atividade 2.2.

## Referências

- Camada `regiao_administrativa` da PBH, dez feições
