"""Ranqueia os elegíveis, atribui a tipologia e seleciona as áreas finais.

Consome: os candidatos elegíveis, a rede de caminhada do OpenStreetMap, e as
         camadas de regionais, equipamentos, áreas verdes e territórios
         informais da PBH.
Produz:  a lista final com tipologia, regional e marcação de validação
         comunitária.
Rodar:   python -m src.pipeline <cidade> --only selecao

A seleção é gulosa e resolve as duas restrições que, sem elas, empilhariam os
pontos no mesmo quarteirão. O espaçamento mínimo é medido por percurso real
sobre a rede de caminhada, e a cota mínima por regional é garantida antes de
completar a lista com os melhores globais.
"""

from __future__ import annotations

import geopandas as gpd
import networkx as nx
import osmnx as ox
import pandas as pd


def rede_caminhada(cfg) -> nx.MultiDiGraph:
    """Grafo de caminhada do município, baixado uma vez e cacheado.

    O cache fica em `outputs_dir`, junto das demais saídas. Os scripts nunca
    criam pasta de projeto dentro de `sources_dir`.
    """
    cache = cfg.caminho("rede_caminhada", ".graphml")
    if cache.exists():
        return ox.load_graphml(cache)

    # O osmnx cacheia as respostas da Overpass em ./cache por padrão, dentro do
    # repositório. Redireciona para outputs_dir, junto das demais saídas.
    ox.settings.cache_folder = cfg.caminho("overpass", "").parent / "overpass"

    mun = gpd.read_file(cfg.raw("malha_municipal"), where=f"cd_mun = '{cfg.cd_mun}'")
    g = ox.graph_from_polygon(mun.to_crs("EPSG:4326").union_all(), network_type="walk")
    ox.save_graphml(g, cache)
    return g


def _nos_mais_proximos(cfg, cand: gpd.GeoDataFrame, g: nx.MultiDiGraph) -> pd.Series:
    pontos = cand.to_crs("EPSG:4326").geometry
    return pd.Series(
        ox.nearest_nodes(g, pontos.x.values, pontos.y.values), index=cand.index
    )


def _alcance(g: nx.MultiDiGraph, no: int, metros: float) -> set:
    """Nós a até `metros` de percurso real do nó dado.

    Uma busca de Dijkstra com corte curto por ponto selecionado basta para
    bloquear todos os candidatos vizinhos de uma vez. São no máximo 90 buscas,
    e não uma matriz de distâncias entre todos os candidatos.
    """
    return set(nx.single_source_dijkstra_path_length(g, no, cutoff=metros, weight="length"))


def raio_de(cfg, tipologia: pd.Series) -> pd.Series:
    """Raio de influência de cada área pela tipologia (ADR-0026)."""
    por_tipo = cfg.metas.get("raio_por_tipologia", {})
    return tipologia.map(por_tipo).fillna(cfg.metas["raio_cobertura_m"])


def areas_por_percurso(cfg, sel: gpd.GeoDataFrame, metros,
                       g: nx.MultiDiGraph | None = None) -> gpd.GeoDataFrame:
    """Trechos de rua a até `metros` de caminhada de cada área, como polígono.

    `metros` é um número só ou uma Series por área, como a de `raio_de`. O
    polígono é o conjunto dos trechos da rede de caminhada com as duas pontas
    dentro do alcance, alargados em 15 m para cobrir a calçada e o lote da
    esquina. Serve para entregar uma região, e não um ponto exato, sem mexer
    nos pontos da seleção (ADR-0024).
    """
    g = g if g is not None else rede_caminhada(cfg)
    nos = _nos_mais_proximos(cfg, sel, g)
    metros = metros if isinstance(metros, pd.Series) else pd.Series(metros, index=sel.index)
    poligonos = []
    for i, no in nos.items():
        alcance = _alcance(g, no, metros[i])
        sub = g.subgraph(alcance)
        if sub.number_of_edges() == 0:
            poligonos.append(sel.at[i, "geometry"].buffer(15))
            continue
        trechos = ox.graph_to_gdfs(sub, nodes=False).to_crs(cfg.crs)
        poligonos.append(trechos.buffer(15).union_all())
    colunas = [c for c in ("ordem", "fase", "tipologia", "regional", "h3_id") if c in sel]
    return gpd.GeoDataFrame(
        sel[colunas].assign(percurso_m=metros.to_numpy()), geometry=poligonos, crs=cfg.crs
    )


def _melhor_por_hexagono(cfg, cand: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Um candidato por hexágono, o melhor pela ordem de preferência de origem.

    Candidatos do mesmo hexágono dividem o IPR e ficam a menos de 200 m um do
    outro, então são intercambiáveis diante de uma área de captação de 800 m.
    Reduzir a um por hexágono corta o custo da busca em uma ordem de grandeza
    sem mudar a cobertura alcançável.
    """
    ordem = {o: i for i, o in enumerate(cfg.metas["preferencia_de_origem"])}
    c = cand.copy()
    c["_origem_rank"] = c["origem"].map(ordem).fillna(len(ordem))
    c = c.sort_values(["ipr", "_origem_rank"], ascending=[False, True])
    return c[~c["h3_id"].duplicated()].drop(columns="_origem_rank")


def selecionar_por_cobertura(
    cfg, elegiveis: gpd.GeoDataFrame, populacao: pd.Series, grade_gdf: gpd.GeoDataFrame
) -> gpd.GeoDataFrame:
    """Seleção gulosa que maximiza a população coberta pela rede.

    A cada passo escolhe o candidato que acrescenta mais população ainda
    descoberta, medida por percurso real até o raio de cobertura. É o problema
    clássico de máxima cobertura, cuja solução gulosa garante ao menos 63% do
    ótimo, e atende ao indicador de cobertura territorial da rede.

    Não há espaçamento mínimo: candidatos próximos cobrem quase a mesma gente e
    o próprio objetivo os descarta, sem precisar de regra à parte.
    """
    raio = cfg.metas["raio_cobertura_m"]
    g = rede_caminhada(cfg)
    cand = _melhor_por_hexagono(cfg, elegiveis[elegiveis["elegivel"]])

    # Cada hexágono habitado é ancorado num nó da rede, e é ali que sua
    # população é contada.
    centros = grade_gdf.set_index("h3_id").geometry.centroid.to_crs("EPSG:4326")
    no_do_hex = pd.Series(
        ox.nearest_nodes(g, centros.x.values, centros.y.values), index=centros.index
    )
    pop_por_no = populacao.groupby(no_do_hex.reindex(populacao.index)).sum()

    cand = cand.assign(no=_nos_mais_proximos(cfg, cand, g))
    captacao = {
        i: set(_alcance(g, no, raio)) & set(pop_por_no.index)
        for i, no in cand["no"].items()
    }

    escolhidos, cobertos = [], set()
    while len(escolhidos) < cfg.metas["n_areas"]:
        ganhos = {
            i: pop_por_no[list(captacao[i] - cobertos)].sum()
            for i in cand.index if i not in escolhidos
        }
        melhor = max(ganhos, key=lambda i: (ganhos[i], cand.at[i, "ipr"]))
        if ganhos[melhor] <= 0:
            # Ninguém novo a cobrir; completa pelos de maior prioridade.
            resto = [i for i in cand.index if i not in escolhidos]
            escolhidos += sorted(resto, key=lambda i: -cand.at[i, "ipr"])[
                : cfg.metas["n_areas"] - len(escolhidos)
            ]
            break
        escolhidos.append(melhor)
        cobertos |= captacao[melhor]

    fora = cand.loc[escolhidos].copy()
    fora["ordem"] = range(1, len(fora) + 1)
    fora["pop_coberta_acumulada"] = [
        pop_por_no[list(set().union(*[captacao[j] for j in escolhidos[: k + 1]]))].sum()
        for k in range(len(escolhidos))
    ]
    return fora.drop(columns=[c for c in ("no",) if c in fora.columns])


def um_por_hexagono_e_tipologia(cfg, elegiveis: gpd.GeoDataFrame,
                                tipologia: pd.Series) -> gpd.GeoDataFrame:
    """Os candidatos que disputam a seleção: um por hexágono e tipologia.

    Fica o de maior IPR e, no empate, o de origem preferida, para que a praça
    não seja descartada só porque um ponto de ônibus do mesmo hexágono vem
    antes.
    """
    cand = elegiveis[elegiveis["elegivel"]].assign(tipologia=tipologia)
    ordem = {o: i for i, o in enumerate(cfg.metas["preferencia_de_origem"])}
    cand = cand.assign(_origem_rank=cand["origem"].map(ordem).fillna(len(ordem)))
    cand = cand.sort_values(["ipr", "_origem_rank"], ascending=[False, True])
    return cand[~cand[["h3_id", "tipologia"]].duplicated()].drop(columns="_origem_rank")


def _no_do_hexagono(grade_gdf: gpd.GeoDataFrame, g: nx.MultiDiGraph) -> pd.Series:
    """Nó da rede de caminhada onde a população de cada hexágono é contada."""
    centros = grade_gdf.set_index("h3_id").geometry.centroid.to_crs("EPSG:4326")
    return pd.Series(ox.nearest_nodes(g, centros.x.values, centros.y.values), index=centros.index)


def tabelas_para_recalculo(cfg, cand: gpd.GeoDataFrame, grade_gdf: gpd.GeoDataFrame,
                           g: nx.MultiDiGraph, raio_max: float, espacamento_max: float
                           ) -> tuple[pd.DataFrame, pd.DataFrame]:
    """As distâncias de caminhada que a seleção usa, como duas tabelas.

    Servem para refazer a seleção no QGIS sem a rede de caminhada
    (`recalcular_rede.py`, ADR-0041). `cobertura` liga cada candidato aos
    hexágonos que ele alcança até `raio_max`; `vizinhos` liga cada candidato
    aos outros candidatos a até `espacamento_max`. As distâncias são as mesmas
    da seleção: do nó do candidato ao nó do hexágono ou do outro candidato.
    """
    no_do_hex = _no_do_hexagono(grade_gdf, g)
    hex_do_no, cand_do_no = {}, {}
    for h, n in no_do_hex.items():
        hex_do_no.setdefault(n, []).append(h)
    for i, n in _nos_mais_proximos(cfg, cand, g).items():
        cand_do_no.setdefault(n, []).append(i)
    cob, viz = [], []
    for no, ids in cand_do_no.items():
        dist = nx.single_source_dijkstra_path_length(g, no, cutoff=max(raio_max, espacamento_max), weight="length")
        alcance_hex = [(h, d) for n, d in dist.items() if d <= raio_max for h in hex_do_no.get(n, ())]
        alcance_cand = [(c, d) for n, d in dist.items() if d <= espacamento_max for c in cand_do_no.get(n, ())]
        for i in ids:
            cob += [(i, h, d) for h, d in alcance_hex]
            viz += [(i, c, d) for c, d in alcance_cand if c != i]
    cobertura = pd.DataFrame(cob, columns=["id_candidato", "h3_id", "caminhada_m"])
    vizinhos = pd.DataFrame(viz, columns=["id_candidato", "id_vizinho", "caminhada_m"])
    return cobertura, vizinhos


def selecionar_por_tipologia(
    cfg, elegiveis: gpd.GeoDataFrame, populacao: pd.Series,
    grade_gdf: gpd.GeoDataFrame, tipologia: pd.Series,
    demanda: pd.Series | None = None, regional: pd.Series | None = None,
) -> gpd.GeoDataFrame:
    """Seleção em três fases, separando o que se constrói do que se adapta.

    1. Os refúgios urbanos da meta, por máxima cobertura. São os que a
       prefeitura constrói do zero.
    2. Os verdes e institucionais, também por ordem de ganho de cobertura, até
       a população coberta chegar à meta. Parque, praça e equipamento público
       já existem e são mais baratos de adaptar, mas a prefeitura não vai
       implantar refúgio em todos, então param na meta.
    3. Os urbanos complementares, por máxima cobertura nos vazios que sobraram,
       até a população coberta chegar à meta.

    Depois das três, a fase 4 continua a fase 2 até não caber mais nenhum
    verde ou institucional. Não faz parte da rede proposta. Serve só para dizer
    quantos mais caberiam e até onde a cobertura iria com eles.

    Em todas as fases nenhum refúgio fica a menos do espaçamento mínimo de
    percurso real de outro já escolhido. Sem isso a fase 4 empilharia praças
    vizinhas, que cobrem a mesma gente.

    `tipologia` é a tipologia de cada candidato elegível, pelo mesmo critério
    de `atribuir_tipologia`, calculada antes da seleção.

    Cada candidato cobre a população a até `raio_cobertura_m` de percurso,
    800 m para todas as tipologias desde a v4 (ADR-0037). Com
    `raio_por_tipologia` no JSON, cada tipologia usa o seu, como na v3
    (ADR-0026).

    Com `demanda` (ADR-0033), o ganho de cada candidato é medido na demanda
    ponderada pela exposição, e não só em moradores, o que leva mais áreas
    para onde há gente na rua e circulando. A meta de 80% e a coluna
    `pop_coberta_acumulada` continuam em moradores.

    Com `regional` (a regional de cada candidato), duas regras valem só para
    os urbanos de algumas regionais (ADR-0038): `espacamento_por_regional`
    troca o espaçamento mínimo do urbano candidato naquela regional, e
    `minimo_urbanos_por_regional` escolhe ali, antes da fase 1, os urbanos que
    faltarem para o mínimo. Esses urbanos contam dentro dos 90 da meta.
    """
    p = cfg.metas["por_tipologia"]
    raio = cfg.metas["raio_cobertura_m"]
    g = rede_caminhada(cfg)

    cand = um_por_hexagono_e_tipologia(cfg, elegiveis, tipologia)
    no_do_hex = _no_do_hexagono(grade_gdf, g)
    # Dicionário em vez de Series: o laço guloso soma milhares de vezes, e a
    # indexação do pandas dominaria o tempo.
    pop_por_no = populacao.groupby(no_do_hex.reindex(populacao.index)).sum().to_dict()
    pop_total = populacao.sum()
    demanda = populacao if demanda is None else demanda
    dem_por_no = demanda.groupby(no_do_hex.reindex(demanda.index)).sum().to_dict()

    cand = cand.assign(no=_nos_mais_proximos(cfg, cand, g))
    raios = raio_de(cfg, cand["tipologia"])
    captacao = {i: _alcance(g, no, raios[i]) & pop_por_no.keys() for i, no in cand["no"].items()}
    soma = lambda nos: sum(pop_por_no[n] for n in nos)
    soma_dem = lambda nos: sum(dem_por_no.get(n, 0.0) for n in nos)

    # Espaçamento de cada candidato: o geral, ou o da regional para os
    # urbanos das regionais listadas (ADR-0038). Guarda-se um conjunto de nós
    # bloqueados por valor de espaçamento.
    espac = p["espacamento_minimo_m"]
    por_regional = p.get("espacamento_por_regional", {})
    reg = (regional.reindex(cand.index) if regional is not None
           else pd.Series(None, index=cand.index, dtype=object))
    urbano = cand["tipologia"] == "Urbano"
    espac_de = pd.Series(espac, index=cand.index, dtype=float)
    for nome, metros in por_regional.items():
        espac_de[urbano & (reg == nome)] = metros
    bloqueados = {m: set() for m in espac_de.unique()}
    maior = max(bloqueados)

    escolhidos, fase_de, cobertos = [], {}, set()

    def tomar(i, fase) -> None:
        escolhidos.append(i)
        fase_de[i] = fase
        cobertos.update(captacao[i])
        dist = nx.single_source_dijkstra_path_length(g, cand.at[i, "no"], cutoff=maior, weight="length")
        for m, nos in bloqueados.items():
            nos.update(n for n, d in dist.items() if d <= m)

    def livre(i) -> bool:
        return cand.at[i, "no"] not in bloqueados[espac_de[i]]

    def guloso(fase, tipos, parar, aceita_ganho_zero, onde=None) -> None:
        livres = set(cand.index[cand["tipologia"].isin(tipos) & (True if onde is None else onde)])
        while not parar():
            livres = {i for i in livres if livre(i)}
            if not livres:
                return
            ganhos = {i: soma_dem(captacao[i] - cobertos) for i in livres}
            melhor = max(ganhos, key=lambda i: (ganhos[i], cand.at[i, "ipr"]))
            if ganhos[melhor] <= 0 and not aceita_ganho_zero:
                return
            tomar(melhor, fase)
            livres.discard(melhor)

    def cobertura() -> float:
        return soma(cobertos) / pop_total

    for nome, minimo in p.get("minimo_urbanos_por_regional", {}).items():
        na_regional = reg == nome
        guloso("1_urbano_meta", ["Urbano"],
               lambda: sum(na_regional[j] for j in escolhidos) >= minimo,
               aceita_ganho_zero=True, onde=na_regional)
    guloso("1_urbano_meta", ["Urbano"],
           lambda: len(escolhidos) >= p["n_urbanos"], aceita_ganho_zero=True)
    na_meta = lambda: cobertura() >= p["meta_cobertura"]
    guloso("2_verde_institucional", ["Verde", "Institucional"], na_meta,
           aceita_ganho_zero=False)
    guloso("3_urbano_complementar", ["Urbano"], na_meta, aceita_ganho_zero=False)
    guloso("4_potencial_verde_institucional", ["Verde", "Institucional"],
           lambda: False, aceita_ganho_zero=True)

    fora = cand.loc[escolhidos].copy()
    fora["fase"] = [fase_de[i] for i in escolhidos]
    fora["ordem"] = range(1, len(fora) + 1)
    acumulado, pop_acum, dem_acum = set(), [], []
    for i in escolhidos:
        acumulado |= captacao[i]
        pop_acum.append(soma(acumulado))
        dem_acum.append(soma_dem(acumulado))
    fora["pop_coberta_acumulada"] = pop_acum
    fora["demanda_coberta_acumulada"] = dem_acum
    return fora.drop(columns="no")


def selecionar(cfg, elegiveis: gpd.GeoDataFrame, regionais: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    meta = cfg.metas["n_areas"]
    cota = cfg.metas["cota_minima_por_regional"]
    distancia = cfg.metas["distancia_minima_m"]

    cand = elegiveis[elegiveis["elegivel"]].copy()
    cand = gpd.sjoin(cand, regionais[["regional", "geometry"]], how="left", predicate="within")
    cand = cand.drop(columns="index_right")

    # Candidatos do mesmo hexágono têm o mesmo IPR, e são muitos, então o
    # desempate decide de fato quais sítios entram. A ordem de preferência das
    # origens está no JSON e prefere o que já é espaço público consolidado, com
    # sombra ou infraestrutura, que é o que a metodologia recomenda adaptar em
    # vez de construir do zero.
    #
    # Desempatar por distância ao resfriamento, que foi a primeira tentativa,
    # faz o contrário: um candidato dentro de uma praça tem distância zero e
    # cai para o fim da fila, eliminando justamente os sítios de Refúgio Verde.
    ordem_origem = {o: i for i, o in enumerate(cfg.metas["preferencia_de_origem"])}
    cand["_origem_rank"] = cand["origem"].map(ordem_origem).fillna(len(ordem_origem))
    cand = cand.sort_values(
        ["ipr", "_origem_rank", "dist_resfriamento_ponto_m"],
        ascending=[False, True, False],
    )

    if cfg.metas["distancia_minima_metrica"] == "percurso_real":
        g = rede_caminhada(cfg)
        cand["no"] = _nos_mais_proximos(cfg, cand, g)
        bloquear = lambda no: _alcance(g, no, distancia)
    else:
        g = None
        distancia = cfg.metas["distancia_minima_fallback_m"]

    escolhidos, bloqueados = [], set()

    def cabe(i) -> bool:
        if g is not None:
            return cand.at[i, "no"] not in bloqueados
        ponto = cand.at[i, "geometry"]
        return all(ponto.distance(cand.at[j, "geometry"]) >= distancia for j in escolhidos)

    def tomar(i) -> None:
        escolhidos.append(i)
        if g is not None:
            bloqueados.update(bloquear(cand.at[i, "no"]))

    # Primeiro a cota de cada regional, depois os melhores globais.
    for _, grupo in cand.groupby("regional", sort=False):
        tomados = 0
        for i in grupo.index:
            if tomados >= cota or len(escolhidos) >= meta:
                break
            if cabe(i):
                tomar(i)
                tomados += 1

    for i in cand.index:
        if len(escolhidos) >= meta:
            break
        if i not in escolhidos and cabe(i):
            tomar(i)

    fora = cand.loc[escolhidos].copy()
    fora["ordem"] = range(1, len(fora) + 1)
    return fora.drop(columns=[c for c in ("no", "_origem_rank") if c in fora.columns])


def atribuir_tipologia(cfg, sel: gpd.GeoDataFrame, verdes: gpd.GeoDataFrame,
                       ndvi: pd.Series) -> pd.Series:
    """Tipologia pelas condições físicas do sítio, não pela pontuação.

    O sítio que já é um equipamento público em funcionamento vira
    Institucional, e isso se lê da origem do candidato, não de uma distância:
    estar a 200 m de uma UBS não faz do ponto de ônibus uma UBS. Sítio dentro
    de parque ou praça, ou em célula de NDVI alto, vira Verde. O resto, que é
    logradouro sem potencial arbóreo imediato, vira Urbano.
    """
    em_verde = sel.index.isin(
        gpd.sjoin(sel[["geometry"]], verdes[["geometry"]], how="inner", predicate="within").index
    )
    verde_por_ndvi = sel["h3_id"].map(ndvi).ge(cfg.tipologia["verde_ndvi_min"]).fillna(False)

    tipo = pd.Series("Urbano", index=sel.index, name="tipologia")
    tipo[em_verde | verde_por_ndvi.to_numpy()] = "Verde"
    tipo[sel["origem"].isin(cfg.tipologia["origens_institucionais"]).to_numpy()] = "Institucional"
    return tipo


def marcar_vistoria(cfg, sel: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Leva para a área selecionada os itens da vistoria do BH Verde.

    Vale para a área que está dentro (ou a até 30 m) de uma área verde
    vistoriada: água, invasão, pessoas em situação de vulnerabilidade social e
    depredação, como 1 ou 0. Não muda a ordem da seleção. A GCLIM pediu esses
    itens para ler o nível de enfrentamento de cada local, e eles servem para
    a vistoria em campo (ADR-0032).
    """
    from .indicadores.resfriamento import bh_verde

    v = bh_verde(cfg)
    itens = [c for c in v.columns if c.startswith("vistoria_")]
    perto = gpd.sjoin_nearest(sel[["geometry"]], v[itens + ["geometry"]], how="left",
                              max_distance=30, distance_col="_d")
    perto = perto[~perto.index.duplicated()]
    return sel.join(perto[itens])


def marcar_territorios_informais(cfg, sel: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Marca os candidatos em vila, favela ou ocupação irregular.

    A metodologia exige escuta prévia e validação comunitária nesses
    territórios, e trata governança comunitária e direito à permanência como
    condição de elegibilidade, não como informação complementar. Como esses
    dois critérios não têm dado, a marcação registra que a hierarquização ali
    é preliminar.
    """
    camadas = [
        gpd.read_file(cfg.pbh(nome), columns=[]).to_crs(cfg.crs)[["geometry"]]
        for nome in ("vila_favela", "ocupacao_irregular")
    ]
    informais = gpd.GeoDataFrame(pd.concat(camadas, ignore_index=True), crs=cfg.crs)
    dentro = gpd.sjoin(sel[["geometry"]], informais, how="inner", predicate="within").index

    fora = sel.copy()
    fora["requer_validacao_comunitaria"] = fora.index.isin(dentro)
    return fora


def subselecao_entregadores(cfg, sel: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Ranqueia as áreas já selecionadas para o refúgio-modelo de entregadores.

    A nota conceitual pede um refúgio modelo com foco em trabalhadores de
    entrega por aplicativo. Não é uma quarta tipologia: é um recorte de público
    dentro do Refúgio Urbano, escolhido entre as áreas que o índice já elegeu.

    O proxy de concentração é o número de estabelecimentos de onde sai entrega
    num raio de caminhada curto, sobretudo restaurantes e lanchonetes, que é
    onde o entregador espera o pedido. Estabelecimentos MEI ficam de fora pelo
    mesmo motivo do critério de fluxo: costumam ser endereço residencial.
    """
    a = gpd.read_file(
        cfg.pbh("atividade_economica"), columns=["CNAE_PRINCIPAL", "IND_MEI"]
    ).to_crs(cfg.crs)
    a["grupo"] = a["CNAE_PRINCIPAL"].astype(str).str.replace(r"\D", "", regex=True).str[:4]
    a = a[a["grupo"].isin(cfg.entregadores["cnae_grupos"]) & (a["IND_MEI"] == "N")]

    raio = cfg.entregadores["raio_busca_m"]
    vizinhanca = gpd.GeoDataFrame(geometry=sel.buffer(raio), crs=cfg.crs)
    dentro = gpd.sjoin(a, vizinhanca, how="inner", predicate="within")

    fora = sel.copy()
    fora["estabelecimentos_entrega"] = (
        dentro.groupby("index_right").size().reindex(sel.index, fill_value=0)
    )
    fora = fora.sort_values("estabelecimentos_entrega", ascending=False)
    fora["ordem_entregadores"] = range(1, len(fora) + 1)
    return fora.head(cfg.entregadores["n_areas"])
