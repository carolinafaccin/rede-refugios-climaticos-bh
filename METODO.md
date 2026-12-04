# Metodologia da rede de refúgios climáticos de Belo Horizonte (v4)

Este documento descreve, em texto, o método que o cálculo deste repositório aplica na versão entregue (v4). Ele parte da metodologia proposta pela Gerência do Clima (GCLIM/SUCLIM/SMMA) da Prefeitura de Belo Horizonte e registra o que foi feito de fato: as bases usadas, as adaptações e o que ficou de fora. A apresentação [`resultados/v4/metodologia-rede-refugios-climaticos-bh_v4.pdf`](resultados/v4/metodologia-rede-refugios-climaticos-bh_v4.pdf) mostra o mesmo conteúdo com mapas, exemplos e números. O que mudou de uma versão para outra está em [`historico/`](historico/).

## 1. Contexto

A Prefeitura de Belo Horizonte, pela GCLIM, estrutura uma rede de refúgios climáticos: pontos de alívio térmico para a população em períodos de calor extremo. Dois refúgios já foram implantados, na Rua dos Carijós, 679 (2024), e na Avenida Olegário Maciel, 742 (2025), e um terceiro está em implantação na Rua Goiás.

A rede tem três tipologias, que funcionam em camadas:

| Tipologia | Escala | Função | Funcionamento |
| --- | --- | --- | --- |
| Refúgio Urbano | Calçada e espaço público | Conforto térmico no dia a dia e apoio a quem anda a pé | Permanente |
| Refúgio Verde | Praças e parques | Resfriamento do entorno pela vegetação e pela água | Permanente |
| Refúgio Institucional | Edificação pública | Proteção à vida em ondas de calor | Acionado por alerta |

A meta que orienta a rede é a da própria proposta da GCLIM para 2030: **80% da população a até 800 m de caminhada de algum refúgio**. A prefeitura definiu também que serão construídos **90 refúgios urbanos**. Os verdes e os institucionais aproveitam parques, praças e equipamentos que já existem e completam a meta de cobertura.

## 2. De onde vem o método

A GCLIM escreveu, em 2026, a metodologia de identificação e priorização de áreas para a rede, apoiada na fundamentação técnico-científica das três tipologias e no quadro de critérios de sítio. A proposta se inspira na ferramenta de priorização de refúgios climáticos de Lisboa (Banza, 2025), que combina variáveis normalizadas numa soma ponderada sobre uma malha de hexágonos.

A proposta tem duas trilhas. A Trilha 1 é um índice multicritério para a cidade formal. A Trilha 2 é uma triagem qualitativa para vilas, favelas, ocupações e quilombos, com filtros fundiários, de risco e de salvaguarda contra remoção, feita com a comunidade. As duas convergem para uma escala de sete níveis de prioridade. Depois do índice vêm a validação de cada sítio em campo e a consolidação num banco de sítios.

O cálculo deste repositório implementa a Trilha 1 e a leva até uma proposta de rede. A Trilha 2 não foi aplicada, porque depende de dado que não existe em base aberta e de escuta comunitária (Seção 8). A validação de sítio em campo continua a cargo da prefeitura: o cálculo aplica só os filtros de sítio que têm dado.

## 3. Visão geral

O cálculo tem três etapas, e cada uma responde a uma pergunta.

1. **Etapa 1, índice de prioridade.** Onde a necessidade de resfriamento é maior? Cada hexágono da cidade recebe uma nota de 0 a 1 e um nível de I a VII.
2. **Etapa 2, elegibilidade.** Onde é possível implantar? Nos hexágonos dos níveis V a VII, locais candidatos passam por filtros físicos.
3. **Etapa 3, seleção da rede.** Quais locais atendem mais pessoas? Uma seleção passo a passo escolhe os 90 urbanos e depois os verdes e institucionais até 80% da população.

## 4. Unidade de análise

A cidade é dividida em hexágonos da malha H3 na resolução 9, com cerca de 0,1 km² cada. São 2.922 hexágonos, que cobrem os 331 km² do município. A malha regular permite comparar qualquer parte da cidade com qualquer outra e juntar dados que vêm em formatos diferentes (pontos, polígonos, setores censitários).

Os dados do Censo 2022, publicados por setor censitário, chegam ao hexágono por interpolação dasimétrica: cada pedaço da sobreposição entre setor e hexágono recebe a parte do setor proporcional ao número de domicílios do Cadastro Nacional de Endereços para Fins Estatísticos (CNEFE 2022) que ele contém.

## 5. Etapa 1: índice de prioridade territorial

### 5.1 Critérios e pesos

Os seis critérios e os pesos são os da proposta da GCLIM. As fontes foram trocadas onde a fonte proposta não estava disponível ou onde a GCLIM enviou uma base melhor.

| Critério | Peso | Mais prioritário quando | O que é medido |
| --- | --- | --- | --- |
| Ilha de calor | 0,30 | mais quente | Temperatura de superfície média, de setembro a abril, 2014 a 2024 (Landsat 8 e 9) |
| Vulnerabilidade | 0,25 | mais vulnerável | IQVU-BH 2016, invertido, e saneamento do Censo 2022 |
| Cobertura vegetal | 0,15 | menos verde | NDVI, área vegetada da SMPU, inventário arbóreo e plantios do Arvorômetro |
| Distância ao resfriamento | 0,15 | mais longe | Caminhada até áreas verdes do BH Verde, parques, áreas protegidas e refúgios existentes, limitada a 800 m |
| Densidade e fluxo | 0,10 | mais gente | Moradores, centralidades, comércio de rua e linhas de ônibus |
| Equipamentos | 0,05 | mais equipamentos | Equipamentos públicos da lista da GCLIM |

Vários critérios juntam mais de um componente. A regra dos pesos é uma só: componente principal vale 1, e componente que a GCLIM apontou como defasado ou incompleto vale 0,5. Cada componente vai a 0 a 1 por reescalonamento min-max, depois de cortar os valores extremos nos percentis 1 e 99, e o critério é a média ponderada dos componentes. Hexágono sem valor num componente fica com a média dos que tem.

**Ilha de calor.** Média da temperatura de superfície (LST) por hexágono nos meses de setembro a abril, de 2014 a 2024, a partir das imagens Landsat 8 e 9 processadas no Google Earth Engine, com máscara de nuvem e sombra. É o mesmo período de estação quente usado pelo Pilar de Pesquisa do projeto Calor e Saúde. A temperatura de superfície não é a temperatura do ar, mas é o dado que cobre a cidade inteira com resolução fina.

**Vulnerabilidade.** Média de dois componentes com o mesmo peso: o Índice de Qualidade de Vida Urbana (IQVU-BH, 2016) de cada Unidade de Planejamento, invertido (qualidade de vida baixa é vulnerabilidade alta), e o percentual de domicílios com alguma carência de saneamento no Censo 2022 (esgoto, água ou lixo). O IQVU chega ao hexágono pela média ponderada pela área, e o saneamento pela ponderação por domicílios. O Índice de Vulnerabilidade da Saúde (IVS-BH, 2012) foi testado e ficou de fora: com ou sem ele, o índice tem correlação de 0,99, e o dado é mais antigo.

**Cobertura vegetal.** Média ponderada de quatro componentes: NDVI médio de 2020 a 2024 (Landsat 8 e 9, peso 1); fração do hexágono com vegetação na classificação de uso do solo da SMPU de 2025, com a vegetação densa contando inteira e a rasteira ou urbana arborizada pela metade (peso 0,5, porque mistura terreno público e privado); árvores vivas do inventário arbóreo por km² (peso 0,5, porque o levantamento ainda não cobre a cidade toda); e plantios do Arvorômetro por km² (peso 0,5, porque árvore recém-plantada ainda não dá sombra). Entra invertido: menos verde é mais prioritário.

**Distância ao resfriamento.** Distância de caminhada, pela rede de ruas do OpenStreetMap, até a infraestrutura de resfriamento mais próxima: as áreas do BH Verde destinadas a parque, praça, área livre de uso público (ELUP) ou preservação, com pelo menos 1.000 m²; os parques municipais; as unidades da Fundação de Parques Municipais e Zoobotânica e as unidades de conservação das camadas do Índice de Áreas Protegidas; e os três refúgios implantados ou em implantação. A distância é cortada em 800 m antes da normalização: estar a 2 km ou a 5 km de uma área verde não muda a urgência, e sem o corte poucos hexágonos muito distantes jogariam o resto da cidade perto de zero. O critério deve ser recalculado a cada ciclo, porque cada refúgio novo o altera.

**Densidade e fluxo.** Média ponderada de quatro componentes: moradores por km² (peso 1); fração do hexágono em centralidade (zoneamento de centralidade regional, centralidades locais e áreas do programa Perto de Casa, peso 1); estabelecimentos de comércio de rua, alimentação e serviços pessoais (peso 0,5); e linhas de ônibus distintas que cruzam o hexágono (peso 0,5). Comércio e ônibus valem metade cada porque juntos medem o fluxo de pedestres. Os microempreendedores individuais ficam de fora, porque costumam usar o endereço de casa e repetiriam a densidade de moradores. Medir só moradores subestimaria a área central: o Hipercentro tem menos moradores por km² que a mediana da cidade, mas concentra muito mais comércio e linhas de ônibus.

**Equipamentos.** Número de equipamentos públicos no hexágono, só os da lista da GCLIM: administração (prefeitura e sedes regionais), assistência social e direitos (CRAS, CREAS e equipamentos de cidadania), CREAR, saúde (centros de saúde, centros de especialidades, saúde mental, UPA, zoonoses), cultura, ginásios e turismo. Escolas não entram, a pedido da GCLIM. São 349 equipamentos.

### 5.2 Cálculo do índice

1. **Normalização.** Cada critério é reescalonado de 0 a 1 sobre os hexágonos do município. O critério em que o valor alto indica menos urgência (cobertura vegetal) entra como 1 menos o valor normalizado, para que valor alto signifique sempre mais prioridade.
2. **Soma ponderada.** O Índice de Prioridade Territorial (IPR) é a soma dos seis critérios normalizados multiplicados pelos pesos e varia de 0 a 1:

   IPR = 0,30 × calor + 0,25 × vulnerabilidade + 0,15 × (1 − cobertura vegetal) + 0,15 × distância ao resfriamento + 0,10 × densidade e fluxo + 0,05 × equipamentos

3. **Classificação.** O índice é dividido em sete níveis de mesma amplitude, do I (menor prioridade) ao VII (maior). A proposta admite as quebras naturais de Jenks quando a distribuição é muito assimétrica, o que não é o caso.

| Nível | Classificação | Implicação recomendada pela proposta |
| --- | --- | --- |
| I | Não recomendado | Não avança |
| II | Muito baixa prioridade | Reavaliação em ciclos futuros, sem orçamento no curto prazo |
| III | Baixa prioridade | Elegível, mas depois de todos os níveis acima |
| IV | Prioridade moderada | Estudo de viabilidade quando houver orçamento |
| V | Prioridade relevante | Banco de sítios candidatos do ciclo orçamentário corrente |
| VI | Alta prioridade | Cronograma de implantação do ciclo corrente |
| VII | Prioridade máxima | Execução imediata, sujeita à validação do sítio |

Só os hexágonos dos níveis V a VII seguem para a Etapa 2. Na v4 são 1.899 dos 2.922 hexágonos.

A mortalidade por calor estimada pelo projeto Calor e Saúde não entra no índice. Ela vem por área de ponderação do IBGE, unidade grande demais para distinguir hexágonos, e já é modelada a partir de temperatura e de condição socioeconômica, que o índice mede por conta própria. Ela pode orientar a ordem de implantação dos refúgios (questão para reflexão na apresentação).

## 6. Etapa 2: elegibilidade

### 6.1 Locais candidatos

Dentro dos hexágonos dos níveis V a VII, viram candidatos: pontos e estações de ônibus, áreas verdes públicas do BH Verde e parques, os equipamentos da lista da GCLIM e cruzamentos de vias. Candidatos a menos de 600 m, em linha reta, de um refúgio implantado ou em implantação saem (400 m no Hipercentro), porque essa área já é atendida. Na v4 são 32.940 candidatos.

### 6.2 Filtros

Fica elegível o candidato que passa em todos os filtros do quadro de critérios de sítio da GCLIM que têm dado:

| Filtro | Parâmetro | Aprovados |
| --- | --- | --- |
| Declividade do trecho de logradouro | até 8% | 53% |
| Rede de água | a menos de 100 m | 99% |
| Rede elétrica | a menos de 50 m | 98% |
| Área de risco geológico | fora de risco de escorregamento ou de inundação | 91% |

Na v4, 15.951 candidatos (48%) passam em todos os filtros, em 1.755 hexágonos. A declividade é o filtro que mais restringe.

Ficaram de fora, por falta de dado, a largura mínima de passeio, a área permeável mínima, a distância a bueiros e a presença de árvore adulta. Eles só podem ser verificados na visita ao local.

### 6.3 Tipologia

A tipologia de cada candidato sai das características do local, não de uma nota própria, e é definida antes da seleção. As regras valem nesta ordem:

1. O candidato é um equipamento da lista da GCLIM: **Institucional**.
2. Está numa área verde pública do BH Verde ou num parque, ou num hexágono com NDVI de pelo menos 0,35: **Verde**.
3. Os demais, logradouros sem potencial imediato de arborização: **Urbano**.

Os candidatos dentro de vila, favela ou ocupação (camadas de vilas e favelas e de ocupações da PBH e base de favelas e comunidades urbanas do IBGE) são marcados para escuta comunitária.

## 7. Etapa 3: seleção da rede

### 7.1 Demanda: moradores ponderados pela exposição

O Censo conta quem mora, mas um refúgio também atende quem está na rua. Por isso cada hexágono recebe uma exposição de 0 a 1, média ponderada de quatro componentes: abordagens a pessoas em situação de rua por km² (peso 1), fração do hexágono em centralidade (peso 1), fluxo, que é a média de comércio de rua e linhas de ônibus (peso 1), e proximidade a galpão de reciclagem, de 1 junto ao galpão a 0 a 800 m (peso 0,5). A demanda do hexágono é:

demanda = moradores × (1 + exposição)

Onde a exposição é maior, cada morador conta mais, até cerca de 1,7 vez. A meta de 80% continua medida em moradores.

### 7.2 Seleção passo a passo

A seleção maximiza a população atendida, e não a dispersão dos refúgios pelo território. Em cada rodada:

1. **Medir.** Para cada local elegível ainda livre, soma-se a demanda dos hexágonos a até 800 m de caminhada que nenhum refúgio escolhido ainda atende.
2. **Escolher.** Entra o local de maior soma. No empate, o de maior índice.
3. **Bloquear.** Os locais a menos de 600 m de caminhada do escolhido saem da disputa (400 m no Hipercentro), para que dois refúgios não atendam as mesmas pessoas.

As distâncias são percursos a pé pela rede de ruas do OpenStreetMap, e não linha reta. Esse tipo de seleção não garante a combinação ótima, mas garante pelo menos 63% do resultado ótimo no problema de máxima cobertura e evita refúgios empilhados, porque quem já está atendido deixa de contar.

A seleção roda em fases:

1. **Hipercentro.** Primeiro, 9 refúgios urbanos novos no Hipercentro, a pelo menos 400 m entre si e dos refúgios existentes. Com os 2 implantados e o da Rua Goiás, o Hipercentro fica com 12 refúgios, o número combinado com a GCLIM para atender a população em circulação e em situação de rua, que o Censo não conta como moradora.
2. **Refúgios urbanos.** Depois, os demais urbanos, a pelo menos 600 m de qualquer outro refúgio, até o total de 90.
3. **Verdes e institucionais.** Por fim, verdes e institucionais, também a pelo menos 600 m, até a rede atender 80% dos moradores.

Depois da meta, a seleção continua só para medir quantos verdes e institucionais ainda caberiam sem redundância. Esses locais ficam na camada `1_areas_potenciais` e não fazem parte da proposta.

### 7.3 Áreas de busca e de influência

O resultado de cada área é um ponto, mas o local exato do refúgio sai da visita da prefeitura. Por isso cada área vem com dois polígonos, medidos pela mesma rede de caminhada:

- **Área de busca**: as ruas a até 300 m de caminhada do ponto, onde procurar o local exato. É metade do espaçamento mínimo de 600 m, então as áreas de busca de refúgios vizinhos não se sobrepõem.
- **Área de influência**: as ruas a até 800 m, a população que o refúgio atende.

## 8. O que a proposta previa e não foi aplicado

| Item da proposta | Situação |
| --- | --- |
| Trilha 2, triagem qualitativa para vilas, favelas, ocupações e quilombos | Não aplicada, por falta de dado e de escuta comunitária. As 18 áreas da rede em vila, favela ou ocupação estão marcadas na coluna `requer_validacao_comunitaria`, e a posição delas é preliminar. |
| Vetos de litígio fundiário e de salvaguarda contra remoção | Não aplicados, por falta de dado. |
| Filtros de largura de passeio, área permeável, bueiros e árvore adulta | Não aplicados, por falta de dado. Ficam para a visita ao local. |
| Gradação do risco geológico | A camada de risco não tem severidade, então o veto vale para qualquer área de risco de escorregamento ou de inundação. |
| Mapeamento da ilha de calor (INPE, 2019), vulnerabilidade climática (ICLEI, 2024), diagnóstico de arborização (SMMA, 2024), contagens de fluxo | Substituídos pelas bases da Seção 5.1, porque não estavam disponíveis em arquivo. |
| Banco de sítios ordenado pelo nível do índice | Substituído pela seleção por cobertura da Seção 7, que responde à meta de 80% a até 800 m. |

## 9. Resultado da v4 e conferências

A rede proposta tem **206 áreas**: 90 urbanas, a construir, e 116 a adaptar (96 verdes e 20 institucionais). Juntas, deixam **80,1% dos moradores** na área de influência de algum refúgio. Os 90 urbanos sozinhos cobrem 54%. Mais 131 verdes e institucionais ainda caberiam sem redundância, até 83,6%. A cobertura varia de 73% (Centro-Sul) a 100% (Hipercentro) entre as regionais.

Duas conferências verificam a plausibilidade do resultado sem mudar o cálculo:

- **Refúgios já implantados.** Os dois refúgios implantados ficam em hexágonos de nível V e VI, nos percentis 59 e 71 do índice.
- **Pontos levantados pela GCLIM.** Dos 51 pontos que a GCLIM já tinha levantado, 45 estão a até 800 m de caminhada de uma área prioritária, 14 coincidem com uma área prioritária (até 300 m) e 47 estão em hexágonos de nível V a VII. O detalhe está na prancha 5.

## 10. Limitações

As limitações de dado e de método estão no [README](README.md#limitações) e na seção 4 da apresentação. A principal é que a rede é um ponto de partida para a prefeitura avaliar locais, e não um mapa exato: cada área precisa de visita, e as áreas em vilas, favelas e ocupações precisam de escuta comunitária antes de qualquer decisão.

## Referências

- BANZA, Manuel. *Refúgios climáticos em Lisboa: ferramenta de priorização territorial*. 2025. Disponível em: https://manuelbanza.github.io/refugios-climaticos-lisboa-priorizar/.
- GCLIM/SUCLIM/SMMA, Prefeitura de Belo Horizonte. *Metodologia de identificação e priorização de áreas: implantação da Rede de Refúgios Climáticos de Belo Horizonte*. 2026. Documento interno.
- GCLIM/SUCLIM/SMMA, Prefeitura de Belo Horizonte. *Rede de Refúgios Climáticos Urbanos: tipologia, critérios técnico-científicos e evidências empíricas*. 2026. Documento interno.
- GCLIM/SUCLIM/SMMA, Prefeitura de Belo Horizonte. *Quadro de análises: critérios de áreas para os Refúgios Climáticos*. 2026. Documento interno.
- IBGE. *Censo Demográfico 2022*: agregados por setores censitários e Cadastro Nacional de Endereços para Fins Estatísticos.
- Uber Technologies. *H3: sistema hexagonal hierárquico de indexação geoespacial*. https://h3geo.org.
