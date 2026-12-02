# Rede de refúgios climáticos de Belo Horizonte

Código do cálculo que prioriza áreas para refúgios climáticos em Belo Horizonte e propõe a rede de refúgios do programa municipal. Desenvolvido pelo **WRI Brasil** a partir da metodologia desenvolvida pela **Gerência do Clima (GCLIM/SUCLIM/SMMA) da Prefeitura de Belo Horizonte**.

Os dados de entrada e os resultados estão no Zenodo: [doi.org/10.5281/zenodo.24761735](https://doi.org/10.5281/zenodo.24761735).

## O que o cálculo faz

O cálculo tem três etapas.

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

Cada escolha do método está registrada em [`decisoes/`](decisoes/), uma decisão por arquivo. O código cita essas decisões pelo número (por exemplo, ADR-0033). O registro é histórico: algumas decisões foram substituídas por outras mais recentes, e cada arquivo diz qual.

## Duas formas de refazer a rede

**No QGIS, sem programar.** O arquivo de resultados do Zenodo traz o GeoPackage e o script [`qgis/recalcular_rede.py`](qgis/recalcular_rede.py). O script refaz a seleção no console Python do QGIS. Ele serve para tirar um local descartado (coluna `excluir` da camada `3_candidatos`) ou mudar raio, meta e número de refúgios. As instruções estão no topo do script.

**Com Python, do começo.** Este repositório refaz todas as etapas a partir das entradas. Isso serve para trocar uma base, um peso ou um filtro.

## Como rodar

Precisa de Python 3.11 ou mais recente.

1. Baixe o código, ou clone com `git clone`.
2. Baixe do Zenodo o arquivo `rede-refugios-climaticos-bh_dados_v4.zip` e descompacte na raiz do repositório. Isso cria a pasta `dados/`, com `entradas/` (as bases recortadas para Belo Horizonte) e `saidas/` (o cache e os intermediários da v4).
3. Crie o ambiente e instale as dependências:

   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows
   source venv/bin/activate       # macOS e Linux
   pip install -r requirements.txt
   ```

4. Rode o cálculo:

   ```bash
   python -m src.pipeline belo_horizonte                     # tudo
   python -m src.pipeline belo_horizonte --from candidatos   # desta etapa em diante
   python -m src.pipeline belo_horizonte --only selecao      # só uma etapa
   ```

As etapas, em ordem, são `grade`, `demanda`, `candidatos`, `elegibilidade`, `selecao` e `saida`. A etapa `saida` grava o GeoPackage e o dicionário de dados em `dados/saidas/v4/3_resultados/`.

Para não sobrescrever a v4, rode um teste noutra pasta com `--cenario`:

```bash
python -m src.pipeline belo_horizonte --cenario testes/beta_meio --ajuste exposicao.beta=0.5
```

O `--ajuste` troca um parâmetro só naquela rodada. Para mudar de vez, edite [`config/belo_horizonte.json`](config/belo_horizonte.json), onde ficam todos os pesos, filtros, metas e caminhos das bases.

A grade, a ponte com o Censo e a rede de caminhada ficam em `dados/saidas/insumos/` e só são refeitas se forem apagadas. Sem a rede de caminhada em cache, o cálculo baixa a rede de ruas do OpenStreetMap de novo, o que demora e pode dar um resultado um pouco diferente, porque o mapa muda com o tempo.

Para usar outras pastas de dados, copie `config/config.local.json.example` para `config/config.local.json` e preencha os caminhos.

Os testes rodam com `python -m pytest tests/`.

## Estrutura

```text
config/belo_horizonte.json   pesos, filtros, metas e caminhos das bases
decisoes/                    registro das decisões do método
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
tests/
```

## Limitações

- A metodologia não passou por validação comunitária. Isso pesa mais nas áreas em vilas, favelas e ocupações, que saem marcadas na coluna `requer_validacao_comunitaria`.
- Alguns filtros previstos não foram aplicados por falta de dado: veto fundiário, salvaguarda antirremoção, largura de passeio, área permeável, distância de bueiro e presença de árvore adulta.
- Temperatura de superfície e NDVI são correlacionados (r = −0,68), o que pode inflar o peso do calor no índice.
- As abordagens a pessoas em situação de rua entram já contadas por hexágono, e não como registros individuais.

## Licença e citação

O código está sob a licença [MIT](LICENSE). Os dados no Zenodo estão sob CC BY 4.0, exceto o que deriva do OpenStreetMap (rede de caminhada, áreas de busca e de influência), que segue a licença ODbL do OpenStreetMap.

Para citar: WRI Brasil. *Rede de refúgios climáticos de Belo Horizonte: código e dados (v4)*. Metodologia da Gerência do Clima (GCLIM) da Prefeitura de Belo Horizonte. 2026. DOI: [10.5281/zenodo.24761735](https://doi.org/10.5281/zenodo.24761735).
