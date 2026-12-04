"""Aplica os filtros físicos de sítio aos pontos candidatos.

Consome: os candidatos da etapa anterior e as camadas de declividade, risco
         geológico e redes de água e de energia da PBH.
Produz:  uma coluna booleana por filtro, mais `elegivel`, que é o E lógico de
         todas.
Rodar:   python -m src.pipeline <cidade> --only elegibilidade

Quatro dos seis filtros do Quadro de Análises da PBH são aplicáveis. Largura de
passeio e área permeável não têm dado que os sustente e ficam declarados como
limitação. Distância de bueiro e presença de árvore adulta também não têm dado.
"""

from __future__ import annotations

import geopandas as gpd
import pandas as pd

from .leitura import ler_camada


def _numerico(s: pd.Series) -> pd.Series:
    """Colunas numéricas da PBH vêm como texto, às vezes com vírgula decimal."""
    return pd.to_numeric(s.astype(str).str.replace(",", ".", regex=False), errors="coerce")


def _declividade(cfg, cand: gpd.GeoDataFrame) -> pd.Series:
    vias = ler_camada(cfg.pbh("declividade"), ["DECLIVIDADE_PERCENTUAL"]).to_crs(cfg.crs)
    vias["declividade_pct"] = _numerico(vias["DECLIVIDADE_PERCENTUAL"])
    vias = vias.dropna(subset=["declividade_pct"])[["declividade_pct", "geometry"]]

    perto = gpd.sjoin_nearest(
        cand[["geometry"]], vias, how="left", max_distance=50, distance_col="_d"
    )
    # Um candidato pode empatar entre dois trechos; fica o mais íngreme, que é
    # o critério conservador.
    return perto.groupby(perto.index)["declividade_pct"].max()


def _em_area_de_risco(cfg, cand: gpd.GeoDataFrame) -> pd.Series:
    risco = gpd.read_file(cfg.pbh("area_risco"), columns=["RISCO_GEOLOGICO"]).to_crs(cfg.crs)
    risco = risco[risco["RISCO_GEOLOGICO"].isin(cfg.filtros["tipos_risco_veto"])]
    atingidos = gpd.sjoin(cand[["geometry"]], risco, how="inner", predicate="within").index
    return pd.Series(cand.index.isin(atingidos), index=cand.index)


def _distancia_a_rede(cfg, cand: gpd.GeoDataFrame, chave: str, indicador: str) -> pd.Series:
    rede = gpd.read_file(cfg.pbh(chave), columns=[indicador]).to_crs(cfg.crs)
    rede = rede[rede[indicador] == "S"][["geometry"]]
    perto = gpd.sjoin_nearest(cand[["geometry"]], rede, how="left", distance_col="_d")
    return perto.groupby(perto.index)["_d"].min()


def _dist_resfriamento(cfg, cand: gpd.GeoDataFrame) -> pd.Series:
    """Distância do ponto ao parque ou praça mais próximo.

    Não é filtro. Serve de desempate na seleção entre candidatos do mesmo
    hexágono, que têm o mesmo IPR mas não a mesma distância.
    """
    from .indicadores.resfriamento import infraestrutura

    perto = gpd.sjoin_nearest(
        cand[["geometry"]], infraestrutura(cfg)[["geometry"]], how="left", distance_col="_d"
    )
    return perto.groupby(perto.index)["_d"].min()


def aplicar(cfg, cand: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    f = cfg.filtros
    fora = cand.copy()

    fora["declividade_pct"] = _declividade(cfg, cand)
    fora["dist_resfriamento_ponto_m"] = _dist_resfriamento(cfg, cand)
    fora["dist_rede_agua_m"] = _distancia_a_rede(cfg, cand, "rede_agua", "IND_RDAGU")
    fora["dist_rede_eletrica_m"] = _distancia_a_rede(cfg, cand, "rede_eletrica", "IND_RE")
    fora["em_area_de_risco"] = _em_area_de_risco(cfg, cand)

    # Candidato sem trecho de declividade a até 50 m não tem como ser aferido e
    # é reprovado, em vez de passar por omissão.
    fora["passa_declividade"] = fora["declividade_pct"].le(f["declividade_max_pct"]).fillna(False)
    fora["passa_rede_agua"] = fora["dist_rede_agua_m"].le(f["distancia_rede_agua_max_m"]).fillna(False)
    fora["passa_rede_eletrica"] = fora["dist_rede_eletrica_m"].le(f["distancia_rede_eletrica_max_m"]).fillna(False)
    fora["passa_risco"] = ~fora["em_area_de_risco"]

    colunas = [c for c in fora.columns if c.startswith("passa_")]
    fora["elegivel"] = fora[colunas].all(axis=1)
    return fora
