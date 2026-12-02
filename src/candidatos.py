"""Gera os pontos candidatos dentro dos hexágonos de prioridade alta.

Consome: a saída da etapa de demanda e as camadas de pontos e estações de
         ônibus, parques, praças e trechos de logradouro da PBH.
Produz:  GeoDataFrame de candidatos com origem, h3_id e o IPR do hexágono.
Rodar:   python -m src.pipeline <cidade> --only candidatos

Só entram candidatos nos hexágonos classificados nos níveis elegíveis, que é o
corte da Etapa 1 da metodologia. Os refúgios já implantados entram como
exclusão, porque a área que eles já atendem não é prioritária.
"""

from __future__ import annotations

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point


def _pontos_de_onibus(cfg) -> gpd.GeoDataFrame:
    """Pontos e estações de ônibus, sem repetir o mesmo abrigo por linha.

    A camada `ponto_de_onibus` tem uma feição por par de ponto e linha, então
    o mesmo abrigo aparece uma vez para cada linha que passa nele. A
    deduplicação é pela geometria: `IDENTIFICADOR_PONTO_ONIBUS` é identificador
    de linha do arquivo, com um valor por feição, e não do abrigo físico. São
    68.852 feições para 9.946 abrigos.
    """
    p = gpd.read_file(cfg.pbh("ponto_onibus"), columns=[]).to_crs(cfg.crs)
    p = p[~p.geometry.to_wkb().duplicated()][["geometry"]]
    p["origem"] = "ponto_de_onibus"

    e = gpd.read_file(cfg.pbh("estacao_onibus"), columns=["NOME"]).to_crs(cfg.crs)[["geometry"]]
    e["origem"] = "estacao_de_onibus"
    return pd.concat([p, e], ignore_index=True)


def _areas_verdes(cfg, poligonos: bool = False) -> gpd.GeoDataFrame:
    """Parques municipais e áreas verdes públicas do BH Verde (ADR-0032).

    Por padrão, um ponto dentro de cada área, garantidamente sobre o
    polígono, que é o candidato. Com `poligonos`, devolve as próprias áreas,
    que a atribuição de tipologia usa para saber se um candidato está dentro
    de um parque ou praça.
    """
    from .indicadores.resfriamento import bh_verde

    parques = gpd.read_file(cfg.pbh("parques")).to_crs(cfg.crs)[["geometry"]]
    parques["origem"] = "parque"
    verdes = bh_verde(cfg)[["geometry"]].copy()
    verdes["origem"] = "praca_ou_parque"

    juntos = pd.concat([parques, verdes], ignore_index=True)
    if not poligonos:
        juntos["geometry"] = juntos.representative_point()
    return gpd.GeoDataFrame(juntos, geometry="geometry", crs=cfg.crs)


def _equipamentos(cfg) -> gpd.GeoDataFrame:
    """Equipamentos públicos em funcionamento, que são os sítios do Refúgio
    Institucional.

    Sem eles entre os candidatos, a tipologia Institucional não teria como ser
    atribuída: nenhum ponto de ônibus ou cruzamento é uma UBS.
    """
    from .indicadores.equipamentos import pontos

    g = pontos(cfg)[["geometry"]].copy()
    g["origem"] = "equipamento_institucional"
    return g


def _intersecoes(cfg) -> gpd.GeoDataFrame:
    """Cruzamentos de vias, achados pelos extremos compartilhados por trechos.

    Um extremo onde três ou mais trechos se encontram é um cruzamento. Sair
    dos extremos é muito mais barato que cruzar 55 mil linhas entre si.
    """
    vias = gpd.read_file(cfg.pbh("trecho_logradouro"), columns=[]).to_crs(cfg.crs)
    extremos = []
    for geom in vias.geometry:
        if geom is None or geom.is_empty:
            continue
        for linha in getattr(geom, "geoms", [geom]):
            coords = list(linha.coords)
            extremos.extend([coords[0], coords[-1]])

    contagem = pd.Series(extremos).value_counts()
    cruzamentos = contagem[contagem >= 3].index
    g = gpd.GeoDataFrame(
        geometry=[Point(xy) for xy in cruzamentos], crs=cfg.crs
    )
    g["origem"] = "intersecao_de_vias"
    return g


def gerar(cfg, demanda: pd.DataFrame, grade: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    elegiveis = demanda[demanda["nivel"].isin(cfg.metas["niveis_elegiveis"])]
    hexes = grade[grade["h3_id"].isin(elegiveis.index)][["h3_id", "geometry"]]

    todos = pd.concat(
        [
            _pontos_de_onibus(cfg),
            _areas_verdes(cfg),
            _equipamentos(cfg),
            _intersecoes(cfg),
        ],
        ignore_index=True,
    )
    todos = gpd.GeoDataFrame(todos, geometry="geometry", crs=cfg.crs)

    dentro = gpd.sjoin(todos, hexes, how="inner", predicate="within").drop(
        columns="index_right"
    )
    dentro = dentro.join(elegiveis[["ipr", "nivel"]], on="h3_id")

    if pontos := cfg.resfriamento["refugios_existentes"]:
        atuais = gpd.GeoDataFrame(
            geometry=[Point(r["lon"], r["lat"]) for r in pontos], crs="EPSG:4326"
        ).to_crs(cfg.crs)
        # Nas regionais com espaçamento próprio (ADR-0038), o afastamento dos
        # refúgios já implantados segue o mesmo valor.
        buffer = pd.Series(cfg.filtros["buffer_refugio_existente_m"], index=dentro.index)
        if por_regional := cfg.filtros.get("buffer_refugio_existente_por_regional_m"):
            reg = gpd.read_file(cfg.pbh("regional"), columns=["NOME"]).to_crs(cfg.crs)
            nome = gpd.sjoin(dentro[["geometry"]], reg, how="left", predicate="within")["NOME"]
            nome = nome[~nome.index.duplicated()]
            buffer = nome.map(por_regional).fillna(buffer)
        perto = dentro.geometry.apply(lambda g: atuais.distance(g).min())
        dentro = dentro[perto >= buffer]

    return dentro.reset_index(drop=True)
