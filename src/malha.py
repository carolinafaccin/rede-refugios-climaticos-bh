"""Monta a grade H3 do município e interpola o Censo para ela.

Consome: fontes.malha_municipal (recorte do município), fontes.setores
         (malha de setores censitários), fontes.cnefe_h3 (domicílios por
         célula H3, do CNEFE) e fontes.censo_dir (agregados por setor).
Produz:  a grade H3, a ponte célula↔setor com pesos dasimétricos, e as duas
         funções de interpolação.
Rodar:   python -m src.pipeline <cidade> --only malha

A ponte é construída por sobreposição geométrica, não lida pronta de
`br_h3_res9.parquet`: aquele arquivo guarda um setor dominante por célula e,
onde os setores são menores que os hexágonos, perde a maior parte deles. Em
Belo Horizonte são 5.137 setores no Censo contra 1.958 naquela ponte, o que
faria a população interpolada cair para 42% da real sem gerar erro nenhum.
"""

from __future__ import annotations

import geopandas as gpd
import h3
import numpy as np
import pandas as pd
from shapely.geometry import Polygon


def grade(cfg) -> gpd.GeoDataFrame:
    """Células H3 que cobrem o município, no CRS da cidade."""
    cache = cfg.etapa("grade")
    if cache.exists():
        return gpd.read_parquet(cache)

    mun = gpd.read_file(
        cfg.raw("malha_municipal"), where=f"cd_mun = '{cfg.cd_mun}'"
    ).to_crs("EPSG:4326")
    if mun.empty:
        raise ValueError(f"município {cfg.cd_mun} não encontrado na malha municipal")

    celulas = h3.geo_to_cells(mun.union_all(), cfg.h3_res)
    geometrias = [
        Polygon([(lon, lat) for lat, lon in h3.cell_to_boundary(c)]) for c in celulas
    ]
    g = gpd.GeoDataFrame(
        {"h3_id": list(celulas)}, geometry=geometrias, crs="EPSG:4326"
    ).to_crs(cfg.crs)

    # Domicílios por célula, do CNEFE. É a superfície auxiliar que torna a
    # interpolação dasimétrica, e não apenas proporcional à área.
    dom = pd.read_parquet(cfg.raw("cnefe_h3")).rename(columns={"qtd_domicilios": "qtd_dom"})
    g = g.merge(dom, on="h3_id", how="left")
    g["qtd_dom"] = g["qtd_dom"].fillna(0)

    g.to_parquet(cache)
    return g


def ponte(cfg, grade_gdf: gpd.GeoDataFrame) -> pd.DataFrame:
    """Pares célula↔setor com os pesos da interpolação dasimétrica.

    `peso_dom` é a fração do setor que cabe na célula e soma 1,0 por setor:
    é o que reparte uma contagem. `peso_piece` é o número esperado de
    domicílios no pedaço: é o que pondera uma média.
    """
    cache = cfg.etapa("ponte")
    if cache.exists():
        return pd.read_parquet(cache)

    setores = gpd.read_file(
        cfg.raw("setores"), where=f"cd_mun = '{cfg.cd_mun}'", columns=["cd_setor"]
    ).to_crs(cfg.crs)
    if setores.empty:
        raise ValueError(f"nenhum setor censitário para o município {cfg.cd_mun}")

    hexes = grade_gdf[["h3_id", "qtd_dom", "geometry"]].copy()
    hexes["area_hex"] = hexes.area
    pedacos = gpd.overlay(hexes, setores, how="intersection", keep_geom_type=True)
    pedacos["area_pedaco"] = pedacos.area

    # Domicílios esperados no pedaço, supondo que os domicílios da célula se
    # distribuem uniformemente dentro dela.
    pedacos["peso_piece"] = (
        pedacos["area_pedaco"] / pedacos["area_hex"] * pedacos["qtd_dom"]
    )

    # Setor sem nenhum domicílio registrado cai para peso por área, para não
    # sumir da interpolação.
    soma = pedacos.groupby("cd_setor")["peso_piece"].transform("sum")
    pedacos["peso_piece"] = pedacos["peso_piece"].where(soma > 0, pedacos["area_pedaco"])
    soma = pedacos.groupby("cd_setor")["peso_piece"].transform("sum")
    pedacos["peso_dom"] = pedacos["peso_piece"] / soma

    p = pedacos[["h3_id", "cd_setor", "peso_dom", "peso_piece"]]
    p.to_parquet(cache)
    return p


def interpolar_extensiva(ponte_df: pd.DataFrame, valores: pd.DataFrame) -> pd.DataFrame:
    """Reparte uma contagem do setor entre as células, por `peso_dom`.

    Vale para variáveis extensivas, que somam: número de pessoas, de
    domicílios, de casos. A soma sobre as células reconstrói o total do setor.
    """
    j = ponte_df.merge(valores, left_on="cd_setor", right_index=True, how="inner")
    colunas = list(valores.columns)
    j[colunas] = j[colunas].mul(j["peso_dom"], axis=0)
    return j.groupby("h3_id")[colunas].sum()


def interpolar_intensiva(ponte_df: pd.DataFrame, valores: pd.DataFrame) -> pd.DataFrame:
    """Média dos setores que caem na célula, ponderada por domicílios.

    Vale para variáveis intensivas, que não somam: percentuais, médias,
    densidades. Repartir uma delas por `peso_dom`, como se fosse extensiva,
    subestima o valor sem gerar erro nenhum — é o engano que o teste pega.
    """
    j = ponte_df.merge(valores, left_on="cd_setor", right_index=True, how="inner")
    colunas = list(valores.columns)
    peso = j["peso_piece"]
    num = j[colunas].mul(peso, axis=0).groupby(j["h3_id"]).sum()
    den = j[colunas].notna().mul(peso, axis=0).groupby(j["h3_id"]).sum()
    # np.nan e não pd.NA: pd.NA transforma o frame em dtype object, que passa
    # despercebido e volta a morder lá na frente.
    return (num / den.where(den > 0, np.nan)).astype(float)


def censo(cfg, variaveis: list[str]) -> pd.DataFrame:
    """Lê variáveis do Censo 2022 por setor censitário, só do município.

    Procura cada variável entre os CSVs de agregados por setor, sem precisar
    saber de antemão em qual arquivo ela está. Algumas colunas do IBGE vêm
    com vírgula decimal entre aspas, então tudo é lido como texto e
    convertido depois; valores suprimidos viram nulo.
    """
    pedidas, achadas = set(variaveis), {}
    for arq in sorted((cfg.sources_dir / cfg.fontes["censo_dir"]).glob("*.csv")):
        colunas = [c for c in pd.read_csv(arq, nrows=0).columns if c in pedidas]
        if not colunas:
            continue
        d = pd.read_csv(arq, usecols=["cd_setor"] + colunas, dtype=str)
        d = d[d["cd_setor"].str.startswith(cfg.cd_mun)].set_index("cd_setor")
        achadas.update({c: d[c] for c in colunas})

    if faltando := pedidas - set(achadas):
        raise ValueError(f"variáveis do Censo não encontradas: {sorted(faltando)}")

    bruto = pd.DataFrame(achadas)
    return bruto.apply(
        lambda s: pd.to_numeric(s.str.replace(",", ".", regex=False), errors="coerce")
    )
