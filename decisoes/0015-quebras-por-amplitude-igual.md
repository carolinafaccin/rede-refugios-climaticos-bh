# ADR-0015: Partir o IPR em sete níveis por faixas de amplitude igual

## Status

Accepted — 2026-09-22

## Contexto

O ADR-0010 decidiu gerar pontos candidatos apenas nos hexágonos classificados
nos níveis V a VII, e previu como risco que sobrassem poucos hexágonos nos
níveis altos. Aconteceu o contrário.

A Seção 5.6 da metodologia admite dois métodos de partição, faixas de amplitude
aproximadamente igual, que é o padrão que ela enuncia primeiro, e quebras
naturais de Jenks, que ela indica como tecnicamente preferível quando a
distribuição for muito assimétrica.

Com Jenks, 1.576 dos 2.922 hexágonos caíram nos níveis V a VII, ou 53,9% do
município. O corte da Etapa 1 deixava de filtrar. A distribuição observada do
IPR não é muito assimétrica, com mediana de 0,298 e máximo de 0,516, então a
condição que justificaria Jenks não se verifica.

Os três métodos foram medidos sobre o IPR real.

| Método | Células nos níveis V a VII | Distribuição do nível I ao VII |
| --- | --- | --- |
| Jenks | 1.576, ou 53,9% | 345, 183, 307, 511, 725, 665, 186 |
| Amplitude igual | 1.439, ou 49,2% | 322, 112, 266, 783, 1.298, 136, 5 |
| Quantil | 1.252, ou 42,8% | 418 em cada nível |

A comparação acima foi medida antes da winsorização dos componentes de
vulnerabilidade. Com ela aplicada, a partição final por amplitude igual dá 321,
114, 247, 719, 1.263, 241 e 17 células do nível I ao VII, e 1.521 células nos
níveis elegíveis. A forma de pirâmide se mantém.

## Decisão

O IPR é partido em faixas de amplitude igual. O método fica no JSON da cidade,
em `metas.metodo_quebra`, com quantil e Jenks disponíveis como alternativa sem
mexer em código.

Pesou que amplitude igual é o padrão enunciado pela metodologia, que a condição
para preferir Jenks não se verifica no dado, e que só a amplitude igual produz
uma pirâmide de verdade, com poucas células no topo. Prioridade máxima volta a
significar alguma coisa quando o nível VII tem 17 células e não 186.

O corte em V a VII decidido no ADR-0010 não muda.

## Alternativas consideradas

- **Quebras naturais de Jenks**: respeita agrupamentos reais do dado, e é o que
  a metodologia reserva para distribuições muito assimétricas, que não é o
  caso. Deixa metade da cidade nos níveis altos.
- **Quantil, ou sétimos**: alinha com a leitura de decil que o Quadro 5 usa ao
  definir o nível I, e é simples de explicar. Transforma os níveis em posição
  na fila e não em intensidade de demanda.
- **Amplitude igual (escolhida)**: é o padrão da metodologia, cabe na
  distribuição observada e produz um topo seletivo.

## Consequências

- Positivas: os sete níveis voltam a descrever intensidade; o relatório pode
  dizer quantas células são de prioridade máxima sem constrangimento; o método
  é parâmetro e não escolha embutida no código.
- Negativas / trade-offs: as faixas de amplitude igual dependem do mínimo e do
  máximo observados, então são sensíveis a valor extremo e não são comparáveis
  entre municípios sem cuidado. O nível V concentra 1.263 células, que é uma
  faixa larga demais para hierarquizar dentro dela, o que é resolvido pelo
  ranqueamento contínuo dentro dos níveis elegíveis.
- Confiança: Alta quanto ao método, Média quanto aos limiares, que dependem da
  distribuição e devem ser reconferidos se os pesos mudarem na atividade 2.2.

## Referências

- [ADR-0010](0010-candidatos-restritos-aos-niveis-altos.md) — o corte em V a VII, inalterado
