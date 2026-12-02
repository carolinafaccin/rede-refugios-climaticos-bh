# ADR-0041: Entregar um GeoPackage organizado, com projeto do QGIS e script para recalcular a rede

## Status

Accepted — 2026-11-10. Vale a partir do cenário `v4`. Não muda o cálculo: o índice, os candidatos e a rede da v4 são os mesmos.

## Contexto

A PBH já disse que tem dificuldade para replicar metodologias, e a GCLIM pediu mais documentação para entender o que foi feito. A equipe técnica trabalha no QGIS e não deve precisar programar nem rodar este repositório. Até a v4, o pacote de dados tinha um GeoPackage com dez camadas sem ordem, um CSV com a lista de áreas e o dicionário. A seleção da rede dependia da rede de caminhada do OpenStreetMap, que não ia no pacote, então ninguém conseguia refazê-la.

## Decisão

1. **Camadas numeradas na ordem do método**: `1_` resultados, `2_` índice (`2_indice_h3` e `2_subcomponentes_h3`, com os subcomponentes da vulnerabilidade, da cobertura vegetal e da densidade nas unidades de origem, só para consulta) e `3_` o que o recálculo da rede usa. Cada camada leva só as colunas do seu passo. A lista e o código estão em `CAMADAS` de `src/saida.py`. Nenhum nome de camada, título ou texto dentro do pacote leva o número da versão; só os nomes dos arquivos entregues. Na revisão do mesmo dia saíram: as camadas de apoio (entregadores, pontos da GCLIM, equipamentos e resfriamento existente), que não servem ao recálculo e, no caso dos equipamentos e do resfriamento, são bases da própria prefeitura já resumidas nos critérios (a conferência dos pontos da GCLIM fica na prancha 5); o `0_leia_me`, que repetia o Excel; e o `3_parametros`, que repetia o topo do script.
2. **Tudo o que a seleção usa vai no GeoPackage, sem a rede de ruas**: os moradores sem arredondar e a exposição por hexágono (`3_demanda_h3`), os candidatos com tipologia, regional, `disputa_selecao` e `ordem_disputa` (`3_candidatos`), as caminhadas de cada candidato até os hexágonos, até 1 km (`3_cobertura`), e até os outros candidatos, até 800 m (`3_vizinhos`). As duas últimas são tabelas sem geometria, porque cada linha é um par com uma distância, e ficam fora do projeto do QGIS. As distâncias saem da mesma rede e dos mesmos nós da seleção (`selecao.tabelas_para_recalculo`).
3. **Script para o console Python do QGIS** (`qgis/recalcular_rede.py`): parâmetros no topo (raio, número de urbanos, meta, espaçamento, regras do Hipercentro, peso da exposição) e a coluna `excluir` em `3_candidatos` para tirar um local. Ele lê o GeoPackage com `sqlite3`, refaz a seleção gulosa em quatro fases e cria duas camadas temporárias. Com os parâmetros da v4, a ordem e as fases das 337 áreas (206 da rede e 131 potenciais) são idênticas às do pipeline. Os empates exatos, entre um verde e um institucional do mesmo hexágono, se resolvem pela mesma ordem de percurso do pipeline, guardada em `ordem_disputa`.
4. **Estilo, projeto e descrições dentro do GeoPackage** (`projeto_qgis.py`, rodado pelo Python do QGIS LTR, hoje o 3.44): cada camada abre com as cores da apresentação, e o projeto `refugios_bh` traz as camadas em grupos, com só a rede e o índice ligados e sem mapa de fundo (o do OpenStreetMap não carregava bem). A descrição de cada coluna vai para a tabela `gpkg_data_columns` (extensão de esquema do GeoPackage), e o QGIS a mostra como comentário do campo.
5. **O CSV sai do pacote e o dicionário fica só no Excel**: as colunas de conferência (bairro, latitude, longitude, link do Google Maps) passam para `1_areas_prioritarias`. O Excel tem as abas camadas, dicionario, fontes (cada base usada, quem produz, o período e o que entrou, inclusive as variáveis do Censo; lista em `documentacao_fontes` no JSON da cidade) e metadados. O zip leva o GeoPackage, o dicionário e o script (`pacote_dados.py`).
6. **Apêndice na apresentação** com o uso dos dados e as mudanças em relação à metodologia original, no lugar do slide de encerramento. Não há documento em Word revisado: o apêndice concentra o que mudou. Os slides não citam os ADRs e explicam que 800 m é o raio de alcance e 600 m (400 m no Hipercentro) a distância mínima entre refúgios. As notas do apresentador saíram de todos os slides.

## Alternativas consideradas

- **Passar o repositório**: a equipe não programa, e o pipeline depende de dados que não vão no pacote.
- **Seleção à mão no QGIS, passo a passo**: são mais de 200 rodadas de "escolher o que cobre mais gente e descontar", lentas e fáceis de errar. O passo a passo fica no apêndice para explicar a lógica, e o script faz a conta.
- **Incluir a rede de caminhada**: dobra o tamanho do pacote e exige rotas no QGIS; as tabelas de distâncias já calculadas bastam para refazer a seleção.
- **Dados brutos numa camada `0_`**: não deixariam refazer os critérios no QGIS (calor de imagens Landsat, Censo por setor, caminhadas pela rede de ruas), muitos são bases da própria prefeitura e o pacote passaria de centenas de MB. A aba fontes e os subcomponentes respondem de onde vem cada número.
- **Dois GeoPackages (resultado e recálculo)**: volta a confusão que o pacote quer evitar; grupos e números resolvem.
- **Documento de metodologia em Word com controle de alterações**: mais completo, mas pesado de revisar para os dois lados; fica para depois, se a GCLIM pedir.
- **Desempate explícito no pipeline (por exemplo, pela origem)**: tornaria o desempate legível, mas mudaria 2 a 3 áreas da v4 já entregue. Fica como opção para a próxima versão.

## Consequências

- Positivas: a prefeitura abre o projeto e vê a rede com as cores da apresentação; consegue tirar um local, mudar o raio (até 1 km), o espaçamento (até 800 m), a meta ou o peso da exposição e ver a nova rede em segundos.
- Negativas / trade-offs: o recálculo usa os candidatos e o índice da v4. Mudar os pesos do índice muda os níveis e, portanto, quais hexágonos geram candidatos, e isso o script não refaz; mudar os pesos serve para mapear o índice, não para refazer a rede. O GeoPackage passa de 20 para 22 MB. O projeto gravado no QGIS 3.44 abre também no 4.x.
- Confiança: Alta — o script reproduz a seleção da v4 sem diferença, testado no QGIS 4.2 e no 3.44 LTR.

## Referências

- `src/saida.py` (`CAMADAS`, `_descricoes_no_gpkg`), `src/selecao.py` (`um_por_hexagono_e_tipologia`, `tabelas_para_recalculo`), `src/pipeline.py` (`etapa_saida`)
