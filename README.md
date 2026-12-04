# Rede de refúgios climáticos de Belo Horizonte

Código do cálculo que prioriza áreas para refúgios climáticos em Belo Horizonte e propõe a rede de refúgios do programa municipal. Desenvolvido pelo **WRI Brasil** a partir da metodologia desenvolvida pela **Gerência do Clima (GCLIM/SUCLIM/SMMA) da Prefeitura de Belo Horizonte**.

Todo o produto está neste repositório. Para ver o resultado, não é preciso programar.

## O que foi entregue (v4)

Tudo fica em [`resultados/v4/`](resultados/v4/):

- [`metodologia-rede-refugios-climaticos-bh_v4.pdf`](resultados/v4/metodologia-rede-refugios-climaticos-bh_v4.pdf): a apresentação da metodologia e dos resultados, com o contexto, as três etapas do cálculo explicadas passo a passo, os resultados, as limitações e as questões para os próximos passos. Os apêndices descrevem os dados e o recálculo no QGIS. É o melhor ponto de partida.
- [`pranchas_a1/`](resultados/v4/pranchas_a1/): os mapas em PDF no formato A1, prontos para imprimir.
  - [`rede/`](resultados/v4/pranchas_a1/rede/): a prancha 0 mostra a rede de refúgios sobre o índice de prioridade e serve para impressão. As pranchas 1 a 5 trazem o índice de prioridade, as áreas elegíveis, a rede de áreas prioritárias, a cobertura da rede e os pontos da GCLIM.
  - [`criterios/`](resultados/v4/pranchas_a1/criterios/): as pranchas 6 a 11 trazem um critério do índice cada: calor, vulnerabilidade, arborização, distância à infraestrutura de resfriamento, densidade e equipamentos.
- [`refugios_belo_horizonte.gpkg`](resultados/v4/refugios_belo_horizonte.gpkg): todas as camadas para abrir no QGIS, já estilizadas e reunidas no projeto `refugios_bh`.
- [`dicionario_de_dados.xlsx`](resultados/v4/dicionario_de_dados.xlsx): as camadas, as colunas, as fontes e os metadados.

O método está descrito em texto em [`METODO.md`](METODO.md), e o que mudou da proposta original da GCLIM até a v4 está em [`historico/`](historico/).

O resto do repositório serve para refazer o cálculo: o código em `src/`, os parâmetros em `config/`, o script do QGIS em `qgis/` e as bases de entrada e os passos intermediários em `dados/`.

## O que o cálculo faz

O cálculo tem três etapas, descritas em detalhe em [`METODO.md`](METODO.md).

1. **Índice de prioridade territorial.** A cidade é dividida em hexágonos H3 de resolução 9 (cerca de 0,1 km² cada). Cada hexágono recebe uma nota de 0 a 1, a soma ponderada de seis critérios normalizados. Depois o índice é classificado em sete níveis.

   | Critério | Peso | Mais prioritário quando |
   | --- | --- | --- |
   | Ilha de calor (temperatura de superfície, set. a abr., 2014–2024) | 0,30 | mais quente |
   | Vulnerabilidade (IQVU-BH e saneamento do Censo 2022) | 0,25 | mais vulnerável |
   | Cobertura vegetal (NDVI, área vegetada, inventário arbóreo, plantios) | 0,15 | menos verde |
   | Distância ao resfriamento (áreas verdes, áreas protegidas, refúgios existentes) | 0,15 | mais longe |
   | Densidade e fluxo de pedestres (moradores, comércio, ônibus, centralidades) | 0,10 | mais denso |
   | Equipamentos públicos (lista da GCLIM) | 0,05 | mais equipamentos |

2. **Locais elegíveis.** Nos hexágonos dos níveis V a VII, pontos e estações de ônibus, praças, parques, equipamentos públicos e cruzamentos de vias viram candidatos. Fica elegível o candidato com declividade de até 8%, rede de água a até 100 m, rede elétrica a até 50 m, fora de área de risco de escorregamento ou inundação e a mais de 600 m de um refúgio existente (400 m no Hipercentro).

3. **Seleção da rede.** Uma busca gulosa escolhe, a cada passo, o local que mais acrescenta população atendida a até 800 m de caminhada pela rede de ruas do OpenStreetMap. Os moradores contam mais onde há mais exposição (pessoas em situação de rua, centralidades, fluxo, galpões de reciclagem). A seleção escolhe primeiro 90 refúgios urbanos, com pelo menos 9 novos no Hipercentro, e depois verdes e institucionais até atender 80% dos moradores.

Na versão entregue (v4), a rede tem 206 áreas: 90 urbanas, 96 verdes e 20 institucionais. Ela atende 80,1% dos moradores. Cada área sai com uma **área de busca** (até 300 m a pé, onde procurar o local exato) e uma **área de influência** (até 800 m a pé, quem o refúgio atende).

## Duas formas de refazer a rede

**No QGIS, sem programar.** Baixe o GeoPackage [`resultados/v4/refugios_belo_horizonte.gpkg`](resultados/v4/refugios_belo_horizonte.gpkg) e o script [`qgis/recalcular_rede.py`](qgis/recalcular_rede.py). O GeoPackage traz um projeto do QGIS, `refugios_bh`, com as camadas já estilizadas. O script refaz a seleção no console Python do QGIS. Ele serve para tirar um local descartado (coluna `excluir` da camada `3_candidatos`) ou mudar raio, meta e número de refúgios. As instruções estão no topo do script.

**Com Python, do começo.** Este repositório refaz todas as etapas a partir das entradas. Isso serve para trocar uma base, um peso ou um filtro.

## Como rodar

Precisa de Python 3.11 ou mais recente.

1. Clone o repositório com `git clone` ou baixe o zip pelo botão "Code" do GitHub. Os dados vêm junto, cerca de 400 MB.
2. Crie o ambiente e instale as dependências:

   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows
   source venv/bin/activate       # macOS e Linux
   pip install -r requirements.txt
   ```

3. Rode o cálculo:

   ```bash
   python -m src.pipeline belo_horizonte                     # tudo
   python -m src.pipeline belo_horizonte --from candidatos   # desta etapa em diante
   python -m src.pipeline belo_horizonte --only selecao      # só uma etapa
   ```

As etapas, em ordem, são `grade`, `demanda`, `candidatos`, `elegibilidade`, `selecao` e `saida`. A etapa `saida` grava o GeoPackage e o dicionário de dados em `dados/saidas/v4/3_resultados/`, pasta que fica fora do git. Esse GeoPackage tem as mesmas camadas do entregue, mas não traz o projeto nem os estilos do QGIS, que foram gravados à parte; a versão entregue é a de `resultados/v4/`.

Os passos intermediários da v4 estão no repositório, em `dados/saidas/v4/2_intermediarios/`. Rodar o cálculo de novo sem `--cenario` os sobrescreve, e o `git status` mostra se algum mudou. Para não mexer na v4, rode um teste noutra pasta, que também fica fora do git:

```bash
python -m src.pipeline belo_horizonte --cenario testes/beta_meio --ajuste exposicao.beta=0.5
```

O `--ajuste` troca um parâmetro só naquela rodada. Para mudar de vez, edite [`config/belo_horizonte.json`](config/belo_horizonte.json), onde ficam todos os pesos, filtros, metas e caminhos das bases.

A grade, a ponte com o Censo e a rede de caminhada ficam em `dados/saidas/insumos/` e só são refeitas se forem apagadas. Sem a rede de caminhada em cache, o cálculo baixa a rede de ruas do OpenStreetMap de novo, o que demora e pode dar um resultado um pouco diferente, porque o mapa muda com o tempo.

Para usar outras pastas de dados, copie `config/config.local.json.example` para `config/config.local.json` e preencha os caminhos.

Os testes rodam com `python -m pytest tests/`.

## Estrutura

```text
METODO.md                    a metodologia em texto
historico/                   o que mudou da proposta original (v0) até a v4
resultados/v4/               o que foi entregue: apresentação, pranchas A1, GeoPackage e dicionário de dados
dados/
  entradas/                  bases recortadas para Belo Horizonte (IBGE, Landsat, PBH, GCLIM)
  saidas/insumos/            grade H3, ponte com o Censo e rede de caminhada
  saidas/v4/2_intermediarios/ passos do cálculo da v4
config/belo_horizonte.json   pesos, filtros, metas e caminhos das bases
qgis/recalcular_rede.py      recálculo da rede no console do QGIS
src/
  pipeline.py                etapas e linha de comando
  malha.py                   grade H3 e interpolação do Censo
  indicadores/               um módulo por critério do índice
  demanda.py                 normalização, soma ponderada e níveis
  exposicao.py               exposição que pondera a demanda da seleção
  candidatos.py              locais candidatos
  elegibilidade.py           filtros dos locais
  selecao.py                 seleção da rede e tipologias
  saida.py                   GeoPackage e dicionário de dados
  leitura.py                 leitura de GeoPackage e GeoParquet
tests/
```

## Dados

- [`resultados/v4/`](resultados/v4/) traz o que foi entregue (ver acima). No GeoPackage, as camadas estão numeradas na ordem do método: `1_` para a rede, as áreas de busca e de influência e as áreas potenciais; `2_` para o índice e os subcomponentes por hexágono; `3_` para as tabelas do recálculo. Cada coluna tem uma descrição gravada no próprio arquivo.
- [`dados/entradas/`](dados/entradas/) traz as bases de entrada recortadas para Belo Horizonte: IBGE (Censo 2022 por setor, setores censitários, CNEFE por hexágono, malha municipal), temperatura de superfície e NDVI do Landsat 8 e 9 por hexágono (Google Earth Engine), dados abertos da PBH e bases enviadas pela GCLIM (BH Verde, áreas protegidas do IAP, área vegetada, inventário arbóreo, Arvorômetro). As abordagens a pessoas em situação de rua vêm só contadas por hexágono. A lista completa, com período e uso de cada base, está na aba "fontes" do dicionário de dados.
- [`dados/saidas/`](dados/saidas/) traz o cache (grade H3, ponte com o Censo e rede de caminhada do OpenStreetMap usada na v4) e os passos intermediários da v4.

As entradas são GeoPackage, CSV e Parquet. As duas que passariam de 100 MB, o limite do GitHub por arquivo, estão em GeoParquet: a declividade dos trechos de logradouro e a área vegetada. O QGIS 3.44 LTR abre GeoParquet normalmente.

## Limitações

- A metodologia não passou por validação comunitária. Isso pesa mais nas áreas em vilas, favelas e ocupações, que saem marcadas na coluna `requer_validacao_comunitaria`.
- Alguns filtros previstos não foram aplicados por falta de dado: veto fundiário, salvaguarda antirremoção, largura de passeio, área permeável, distância de bueiro e presença de árvore adulta.
- Temperatura de superfície e NDVI são correlacionados (r = −0,68), o que pode inflar o peso do calor no índice.
- As abordagens a pessoas em situação de rua entram já contadas por hexágono, e não como registros individuais.

## Licença e citação

O código está sob a licença [MIT](LICENSE). Os dados em `dados/` e `resultados/` estão sob CC BY 4.0, exceto o que deriva do OpenStreetMap (rede de caminhada, áreas de busca e de influência), que segue a licença ODbL do OpenStreetMap (© colaboradores do OpenStreetMap). Os dados do IBGE e da Prefeitura de Belo Horizonte mantêm as condições de uso das fontes originais.

Para citar: WRI Brasil. *Rede de refúgios climáticos de Belo Horizonte: código e dados (v4)*. Metodologia da Gerência do Clima (GCLIM) da Prefeitura de Belo Horizonte. 2026. Disponível em: https://github.com/carolinafaccin/rede-refugios-climaticos-bh.
