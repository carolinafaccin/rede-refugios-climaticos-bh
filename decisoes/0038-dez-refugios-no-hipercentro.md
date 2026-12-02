# ADR-0038: Espaçamento de 400 m e mínimo de áreas novas no Hipercentro

## Status

Accepted — 2026-11-09. Complementa o [ADR-0022](0022-noventa-urbanos-e-rede-por-tipologia.md) e o [ADR-0033](0033-selecao-por-demanda-ponderada-pela-exposicao.md). Vale a partir do cenário `v4`. Revisto no mesmo dia: o mínimo passou de 8 para 10 áreas novas, a pedido da GCLIM, e depois para 9, quando o refúgio em implantação da Rua Goiás entrou no cálculo ([ADR-0040](0040-refugio-em-implantacao-no-calculo.md)). Ver Decisão 3.

## Contexto

Na v3, o Hipercentro ficou com 2 áreas novas, que somadas aos 2 refúgios já implantados davam 4 em 2,2 km². Pesar a demanda pela exposição (ADR-0033) não mudou isso: o Hipercentro tem poucos moradores, os refúgios existentes afastavam candidatos num raio de 600 m, e o espaçamento mínimo de 600 m entre refúgios limitava quantos cabiam. Na reunião de 09/11/2026, a GCLIM pediu mais refúgios urbanos no Hipercentro: primeiro testar um espaçamento de 400 m entre urbanos ali e ver se o total chega perto de 10; se não chegar, fixar um mínimo de 10.

## Decisão

1. No Hipercentro, os urbanos candidatos ficam a pelo menos 400 m de percurso de qualquer refúgio já escolhido (`metas.por_tipologia.espacamento_por_regional`), e o afastamento dos refúgios já implantados também cai para 400 m (`filtros.buffer_refugio_existente_por_regional_m`). No resto da cidade seguem 600 m.
2. Só com o espaçamento, a seleção pôs 3 áreas novas no Hipercentro (5 refúgios com os existentes). Por isso entra também um mínimo de urbanos novos no Hipercentro (`metas.por_tipologia.minimo_urbanos_por_regional`). Essas áreas são escolhidas antes dos demais urbanos, pela mesma regra de ganho de demanda ponderada, e contam dentro dos 90.
3. O mínimo é de **9 áreas novas**, que com os 3 refúgios existentes (2 já implantados e 1 em implantação na Rua Goiás) dão 12 no Hipercentro, como a GCLIM pediu por e-mail de 09/11/2026. A primeira rodada da v4 usou 8; a segunda, 10, com o refúgio em implantação fora do cálculo (ADR-0039); a final usa 9, com ele dentro (ADR-0040).

## Alternativas consideradas

- **Só o espaçamento de 400 m**: 3 áreas novas, longe das 10 combinadas.
- **Mínimo de 8 áreas novas (10 refúgios com os existentes)**: foi a primeira leitura da reunião, substituída pelo pedido de 12 refúgios da GCLIM. Resultado guardado como referência: 201 áreas, urbanos cobrindo 54,3%.
- **Mínimo de 10 áreas novas, com o refúgio em implantação fora do cálculo**: segunda rodada da v4 (204 áreas, 80,0%), substituída pelo ADR-0040, porque uma área nova ficaria redundante com o refúgio que vai existir.
- **Mínimo fora dos 90 urbanos**: mudaria a meta de 90 da prefeitura.

## Consequências

- Efeito no resultado: 9 áreas novas no Hipercentro, todas urbanas, 5,4 refúgios por km² contando os existentes, contra 0,6 na média da cidade. Os urbanos do Hipercentro saem dos 90 de outras regionais, e a cobertura dos urbanos cai de 56,5% (só o espaçamento, com 2 refúgios existentes) para 53,8%; a rede tem 206 áreas para chegar a 80,1%, e o potencial chega a 83,6%. A cobertura por regional muda no máximo uns 2 pontos percentuais.
- Negativas / trade-offs: o mínimo põe refúgios onde o ganho de cobertura de moradores é pequeno; a justificativa é a população em circulação e em situação de rua, que o Censo não conta como moradora.
- Confiança: Média — o total de 12 é um combinado com a GCLIM, não sai do cálculo.

## Referências

- `src/selecao.py` (`selecionar_por_tipologia`), `src/candidatos.py`
