"""Critério: presença de equipamentos institucionais candidatos (peso 0,05).

Consome: as camadas da PBH listadas em `equipamentos.camadas`, cada uma com o
         filtro de categoria que a deixa só com os equipamentos da lista da
         GCLIM (ADR-0025).
Produz:  Series `equipamentos` (contagem por célula) indexada por h3_id.
Sentido: direto — mais equipamentos é mais prioritário.

A mesma lista alimenta os candidatos de origem `equipamento_institucional` e,
por eles, a tipologia Institucional na Etapa C. Escola não entra: a GCLIM
prefere não levar movimento para a frente das escolas (reunião de 14/10/2026).
"""

import geopandas as gpd
import pandas as pd

# Campos de nome e categoria de cada camada da PBH. Os nomes variam de uma
# camada para outra, e a de assistência traz espaço no início do nome do campo.
_CAMPOS = {
    "nome": ["NOME", "NOME_ENTIDADE", "NOME_EQUIPAMENTO_CIDADANIA", "NOME_SEDE_REGIONAL",
             "NOME_CENTRO_ATEND_TURISTA", "NOME_REFERENCIA_LOCALIZACAO"],
    "categoria": ["CATEGORIA", "DESC_CATEGORIA", "TIPO", "TIPO_REFERENCIA_LOCALIZACAO"],
}


def _camada(cfg, regra: dict) -> gpd.GeoDataFrame:
    """Uma camada já filtrada, com um ponto por equipamento.

    A sede da Prefeitura vem como polígono do lote; vira o ponto interno.
    """
    gdf = gpd.read_file(cfg.pbh(regra["camada"])).to_crs(cfg.crs)
    gdf.columns = [c.strip() if c != "geometry" else c for c in gdf.columns]
    if col := regra.get("coluna"):
        valores = gdf[col].astype(str).str.strip()
        if "valores" in regra:
            gdf = gdf[valores.isin(regra["valores"])]
        if "excluir" in regra:
            gdf = gdf[~valores.isin(regra["excluir"])]
    gdf = gdf.set_geometry(gdf.geometry.representative_point())
    t = gpd.GeoDataFrame(
        {"camada": regra["camada"], "area": regra["area"]},
        index=gdf.index, geometry=gdf.geometry, crs=cfg.crs,
    )
    for alvo, opcoes in _CAMPOS.items():
        t[alvo] = next((gdf[c] for c in opcoes if c in gdf.columns), None)
    return t[["camada", "area", "nome", "categoria", "geometry"]]


def listagem(cfg) -> gpd.GeoDataFrame:
    """Os equipamentos contados, com área, nome e categoria, para conferência."""
    partes = [_camada(cfg, regra) for regra in cfg.equipamentos["camadas"]]
    return gpd.GeoDataFrame(pd.concat(partes, ignore_index=True), crs=cfg.crs)


def pontos(cfg) -> gpd.GeoDataFrame:
    return listagem(cfg)[["camada", "geometry"]]


def calcular(cfg, grade) -> pd.Series:
    dentro = gpd.sjoin(pontos(cfg), grade[["h3_id", "geometry"]], how="inner", predicate="within")
    return (
        dentro.groupby("h3_id").size()
        .reindex(grade["h3_id"], fill_value=0)
        .astype(float)
        .rename("equipamentos")
    )
