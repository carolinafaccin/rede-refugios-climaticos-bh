# ADR-0024: Entregar cada área como região de busca e de influência, não só como ponto

## Status

Accepted — 2026-10-14. Vale a partir do cenário `v3`.

## Contexto

Na reunião de 14/10/2026 a prefeitura disse que os pontos da seleção não refletem necessariamente o local real, que eles classificam o local como apto ou não apto em campo e que precisam de flexibilidade para achá-lo. Perguntaram se o ponto pode ser tratado como âncora e se dá para dar a cada refúgio uma área de influência. Criar mais pontos não resolve, porque cada ponto novo muda o cálculo guloso da rede.

## Decisão

Os pontos continuam sendo o resultado da seleção, e o GeoPackage ganha duas camadas de polígonos, um por área, medidos pela mesma rede de caminhada do OpenStreetMap usada na cobertura.

A **área de busca** reúne os trechos de rua a até 300 m de caminhada do ponto. É onde a equipe procura o local exato. O valor é metade do espaçamento mínimo de 600 m entre refúgios (ADR-0022), o que garante que as áreas de busca de dois refúgios vizinhos não se sobrepõem, a não ser pela faixa de alargamento dos trechos (na v3, um único par, com 88 m²). Fica em `metas.area_de_busca_m`.

A **área de influência** reúne os trechos a até 800 m, o raio de cobertura. Mostra quem o refúgio atende. As áreas de influência se sobrepõem, porque a rede foi desenhada para cobrir a população e não para dividir o território.

Os dois polígonos são os trechos com as duas pontas dentro do alcance, alargados em 15 m.

## Alternativas consideradas

- **Buffer circular em volta do ponto**: simples, mas atravessa quadras, morros e a linha do trem, e promete alcance que não existe a pé.
- **Polígonos pela rede de caminhada (escolhida)**: mesma métrica da seleção, e a forma mostra por onde se chega de fato.
- **Ponto mais hexágono H3**: a célula de 0,1 km² é arbitrária em relação às ruas e não diz nada sobre quanto o ponto pode se deslocar.
- **Gerar vários pontos alternativos por área**: muda a seleção gulosa e foi o que a reunião pediu para evitar.

## Consequências

- Positivas: a prefeitura recebe uma região de trabalho sem que o cálculo da rede mude, e a área de influência responde à pergunta sobre o alcance de cada refúgio.
- Negativas / trade-offs: deslocar o refúgio dentro da área de busca altera a população coberta, às vezes para mais e às vezes para menos. A cobertura informada vale para o ponto, não para qualquer lugar da área de busca. Trechos cortados no limite do alcance ficam de fora do polígono.
- Confiança: Média — o raio de 300 m é uma proposta para discutir com a prefeitura.

## Referências

- `src/selecao.py` (`areas_por_percurso`), `src/pipeline.py` (`etapa_saida`)
- [ADR-0022](0022-noventa-urbanos-e-rede-por-tipologia.md), de onde vem o espaçamento de 600 m
