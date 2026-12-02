# ADR-0040: Contar o refúgio em implantação da Rua Goiás como refúgio existente

## Status

Accepted — 2026-11-09. Substitui a Decisão 3 do [ADR-0039](0039-conferencia-dos-pontos-da-gclim.md) e revê a Decisão 3 do [ADR-0038](0038-dez-refugios-no-hipercentro.md). Vale a partir do cenário `v4`.

## Contexto

Por e-mail de 09/11/2026, a GCLIM informou um refúgio em implantação na Rua Goiás, 156 a 186, no Hipercentro, e pediu 12 refúgios ali: os 2 já implantados, ele e 9 áreas novas. A primeira versão da v4 deixou esse refúgio fora do cálculo, para não refazer o índice e a seleção, e pôs 10 áreas novas (ADR-0039). Ao revisar o mapa do Hipercentro, a equipe viu que uma área nova ficava a poucas centenas de metros do refúgio em implantação, que será um refúgio de fato.

## Decisão

O refúgio em implantação entra em `resfriamento.refugios_existentes`, marcado com `situacao: "em implantação"`, e conta como os implantados: no critério de distância ao resfriamento e no afastamento mínimo dos candidatos (400 m no Hipercentro). O mínimo de áreas novas no Hipercentro cai de 10 para 9, e o total segue em 12. A comparação da Seção 9 (slide "Comparação com refúgios já implantados") continua só com os 2 implantados, porque o terceiro não foi escolhido pelo estudo que essa seção manda contrastar.

## Alternativas consideradas

- **Deixar o refúgio fora do cálculo, com 10 áreas novas (ADR-0039)**: uma das áreas novas ficaria redundante com um refúgio que vai existir.
- **Contar o refúgio no cálculo (escolhida)**: refaz o índice e a seleção, mas a rede passa a partir dos 3 refúgios que a cidade terá.
- **Incluir o refúgio também na validação da Seção 9**: ele não vem do mesmo estudo dos dois primeiros, e a validação perderia o sentido.

## Consequências

- Efeito no resultado: 206 áreas (90 urbanas, 96 verdes e 20 institucionais) e 80,1% da população coberta, contra 204 áreas e 80,0% na primeira versão da v4. Os urbanos cobrem 53,8% (53,4% antes), e o potencial chega a 83,6% com mais 131 locais. O Hipercentro tem 9 áreas novas e 3 refúgios existentes, 5,4 por km². Na conferência dos 51 pontos da GCLIM, 45 ficam a até 800 m de uma área prioritária, 14 coincidem com uma (até 300 m) e os mesmos 6 ficam fora, entre 805 e 982 m.
- Negativas / trade-offs: o resultado muda na cidade toda, não só no Hipercentro, porque o índice é recalculado; a primeira versão da v4 não foi enviada à GCLIM, então não há duas versões em circulação.
- Confiança: Alta — o refúgio vai existir, e a regra é a mesma dos implantados.

## Referências

- `config/cidades/belo_horizonte.json` (`resfriamento.refugios_existentes`, `metas.por_tipologia.minimo_urbanos_por_regional`)
