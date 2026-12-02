# ADR-0036: Somar o inventário arbóreo à cobertura vegetal, com peso 0,5

## Status

Accepted — 2026-11-04. Complementa o [ADR-0030](0030-cobertura-vegetal-com-ndvi-area-vegetada-e-arvorometro.md). Vale a partir do cenário `v3`.

## Contexto

O ADR-0030 registrou que o inventário de arborização não tinha sido enviado. Ele tinha vindo no e-mail da GCLIM de 27/10/2026 (`cadastroarboreo_árvore_21-10-2026_1404.gpkg`) e só foi visto em 04/11. São 289.134 registros em pontos (280.019 árvores e 9.115 tocos), do levantamento de campo das Gerências Regionais de Manutenção, quase todo de 2023 a 2026. Na reunião de 27/10, a GCLIM disse que o inventário "é defasado, não tem todas as regiões" e que por isso deveria ter peso menor. A cobertura é desigual: a Pampulha tem 84.788 registros e o Hipercentro 3.153, e 30% dos hexágonos não têm nenhuma árvore cadastrada.

## Decisão

O inventário entra como quarto componente do critério de cobertura vegetal: árvores vivas por km² no hexágono (`TIPO_INDIVIDUO = Árvore`, sem os registros com `STATUS_EXCLUSAO = SIM`), com peso 0,5 pela regra do ADR-0029 para dado incompleto. Os pesos ficam NDVI 1, área vegetada 0,5, inventário 0,5 e Arvorômetro 0,5. A classe de altura não entra, porque veio sem dicionário.

## Alternativas consideradas

- **Deixar o inventário de fora**: a GCLIM pediu o cruzamento, e o dado mede a arborização das calçadas, que é a sombra de quem caminha.
- **Inventário com peso 0,5 (escolhida)**: segue a regra única de subpesos e o pedido de peso menor.
- **Usar o inventário como filtro de árvore adulta na Etapa B**: com a cobertura incompleta, a falta de árvore cadastrada não quer dizer falta de árvore.
- **Ponderar pela classe de altura**: as classes 1 a 4 vieram sem a faixa de altura de cada uma.

## Consequências

- Positivas: o critério passa a ver a arborização viária. O inventário tem correlação de −0,20 com o NDVI, porque as árvores cadastradas estão nas ruas do tecido urbano e não nas matas e parques, então traz informação nova.
- Efeito no resultado: o critério de cobertura vegetal tem correlação de 0,93 com a rodada sem o inventário, e o índice, de 0,996. 93% dos hexágonos ficam no mesmo nível; 177 descem um nível e 29 sobem. Os níveis V a VII passam de 1.941 para 1.899 hexágonos. A rede passa de 203 para 206 áreas (90 urbanas, 103 verdes e 13 institucionais), com os mesmos 80,1% de cobertura; 188 das 206 áreas ficam no mesmo ponto e 191 a menos de 300 m de uma área da rodada anterior. O potencial cai de 140 para 130 locais (até 83,9%).
- Negativas / trade-offs: hexágono ainda não levantado aparece sem árvore e fica um pouco mais prioritário. O peso 0,5 limita esse efeito, e ele diminui conforme o levantamento avança.
- Confiança: Média.

## Referências

- `src/indicadores/arborizacao.py`
