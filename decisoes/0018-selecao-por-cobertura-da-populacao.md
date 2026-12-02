# ADR-0018: Selecionar por máxima cobertura da população, não por dispersão

## Status

Accepted — 2026-09-22

## Contexto

O ADR-0008 adotou espaçamento mínimo de 600 m de percurso real entre refúgios,
e o ADR-0009 adotou cota mínima de cinco áreas por regional. As duas regras
produzem dispersão territorial.

A leitura da `metodologia_criterios` mostrou que o parâmetro de 600 m foi
invertido. O Quadro 6 pede percurso real de **até** 600 m entre refúgios
contíguos, o que é teto e requisito de continuidade da rede. O ADR-0008
implementou como piso, o que é dispersão, e portanto trabalha contra a
continuidade que a metodologia pede.

Medidos os indicadores da Seção 7 da `metodologia_rede` sobre a seleção
dispersa, a população a até 800 m de percurso de algum dos 90 refúgios era de
26,1%, contra a meta de 80% para 2030.

A coordenação do projeto decidiu priorizar a meta de cobertura em vez da
distribuição das 90 unidades por todo o município, e usar apenas os critérios
da metodologia, sem os adicionais.

## Decisão

A seleção passa a maximizar a população coberta pela rede. A cada passo escolhe
o candidato que acrescenta mais população ainda descoberta, medida por percurso
real de caminhada até o raio de cobertura de 800 m. É o problema clássico de
máxima cobertura, e a solução gulosa garante ao menos 63% do ótimo.

Saem as duas regras de dispersão. A cota por regional era invenção deste
cálculo e não consta de documento nenhum. O espaçamento mínimo deixa de ser
necessário porque candidatos próximos cobrem quase a mesma população e são
descartados pelo próprio objetivo.

O modo anterior segue disponível em `metas.modo_selecao`.

## Alternativas consideradas

- **Dispersão com espaçamento e cota (anterior)**: alcance territorial máximo e
  presença garantida em toda regional, ao custo de 26,1% de cobertura e de 90
  pontos isolados que não formam rede.
- **Máxima cobertura (escolhida)**: atende ao indicador que a própria
  metodologia propõe e usa só critérios dela.
- **Continuidade estrita, com refúgios contíguos a até 600 m**: seria a leitura
  literal do Quadro 6, e produziria poucos corredores costurados com o resto da
  cidade descoberto. Não foi escolhida porque a meta de cobertura é populacional
  e não de corredor.

## Consequências

- Positivas: a cobertura subiu de 26,1% para 56,0% da população com as mesmas 90
  unidades. Sem a cota, a distribuição regional ficou mais equilibrada do que
  com ela, e todas as dez regionais receberam áreas. Duas regras inventadas
  saíram do cálculo.
- Negativas / trade-offs: as áreas em vila, favela ou ocupação caíram de 25 para
  12, porque a maximização de cobertura favorece tecido denso e contínuo e
  favela em encosta cobre menos gente por unidade. Se a presença nesses
  territórios for prioridade, volta como critério adicional. O Hipercentro
  recebe uma única área. A regional tem 2,2 km², e os dois refúgios já
  implantados, ambos nela, excluem candidatos a menos de 600 m em cerca de 60%
  da sua área (ADR-0021). Esses dois não entram na conta de cobertura, então a
  cobertura real do Hipercentro é maior que a medida. Na primeira rodada deste
  ADR, antes do ADR-0021, eram duas áreas.
- Confiança: Alta quanto ao método, que é padrão para o problema; Média quanto
  ao efeito sobre vilas e favelas, que precisa de decisão política.

## Referências

- [ADR-0008](0008-espacamento-por-percurso-real.md) e [ADR-0009](0009-cota-minima-por-regional.md), substituídos
