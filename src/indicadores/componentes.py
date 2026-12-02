"""Apoio comum aos critérios que juntam mais de um componente.

Todo componente vai a 0 a 1 por min-max winsorizado e entra numa média
ponderada. A regra dos pesos é uma só em todo o índice (ADR-0029): componente
principal vale 1, e componente que a GCLIM apontou como defasado ou incompleto
vale 0,5. Célula sem valor num componente fica com a média dos que tem.
"""

import numpy as np
import pandas as pd


def winsor_minmax(df: pd.DataFrame, faixa=(0.01, 0.99)) -> pd.DataFrame:
    lo, hi = faixa
    w = df.clip(lower=df.quantile(lo), upper=df.quantile(hi), axis=1)
    amplitude = (w.max() - w.min()).replace(0, np.nan)
    return ((w - w.min()) / amplitude).astype(float)


def media_ponderada(df: pd.DataFrame, pesos: dict) -> pd.Series:
    """Média ponderada por linha, ignorando o componente sem valor."""
    usados = {c: p for c, p in pesos.items() if p > 0}
    if faltam := set(usados) - set(df.columns):
        raise ValueError(f"componentes sem coluna: {sorted(faltam)}")
    valores = df[list(usados)]
    w = pd.DataFrame({c: valores[c].notna() * p for c, p in usados.items()}, index=df.index)
    return (valores.fillna(0) * pd.Series(usados)).sum(axis=1) / w.sum(axis=1).replace(0, np.nan)


def fracao_coberta(grade, poligonos, valor=None) -> pd.Series:
    """Fração da área de cada célula coberta pelos polígonos.

    Com `valor`, cada pedaço pesa pelo valor da coluna (de 0 a 1), o que dá
    uma fração ponderada, como a de vegetação densa contando inteira e a
    rasteira pela metade.
    """
    import geopandas as gpd

    cols = ["geometry"] + ([valor] if valor else [])
    pedacos = gpd.overlay(grade[["h3_id", "geometry"]], poligonos[cols], how="intersection",
                          keep_geom_type=True)
    pedacos["a"] = pedacos.area * (pedacos[valor] if valor else 1.0)
    area = grade.set_index("h3_id").area
    return (pedacos.groupby("h3_id")["a"].sum().reindex(area.index).fillna(0) / area).clip(upper=1)
