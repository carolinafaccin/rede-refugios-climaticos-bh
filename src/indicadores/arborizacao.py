"""Critério: cobertura vegetal (peso 0,15).

Consome: fontes.ndvi — NDVI médio por célula H3 res9, Landsat 8/9, composição
         mediana de 2020 a 2024; a classificação de área vegetada da SMPU
         (CBERS-4, 2025), o inventário arbóreo da PBH (levantamento de campo,
         2023 a 2026) e os plantios do Arvorômetro (2020 a 2026), recebidos
         da GCLIM.
Produz:  Series `arborizacao` (0 a 1, mais é mais verde) indexada por h3_id.
Sentido: invertido — menos verde é mais prioritário.

Desde a v3 (ADR-0030 e ADR-0036) o critério cruza quatro componentes, como
pediu a GCLIM: o NDVI, com peso 1, e com peso 0,5 a fração da célula com
vegetação na classificação da SMPU (densa conta inteira, rasteira ou urbana
arborizada pela metade), a densidade de árvores do inventário arbóreo e a
densidade de plantios recentes do Arvorômetro. Os três últimos pesam menos
porque a área vegetada mistura terreno público e privado, que pode ser
impermeabilizado, o inventário ainda não cobre a cidade toda e o plantio
recente ainda não dá sombra.

O NDVI sozinho continua servindo à Etapa C, na atribuição da tipologia Verde
(`ndvi`), e de proxy para presença de árvore adulta na Etapa B.
"""

import geopandas as gpd
import pandas as pd

from .componentes import fracao_coberta, media_ponderada, winsor_minmax


def ndvi(cfg, grade) -> pd.Series:
    df = pd.read_csv(
        cfg.raw("ndvi"), usecols=["h3_id", "cd_setor", "qtd_dom", "ndvi_mean"], dtype={"cd_setor": str}
    )
    df = df[df["cd_setor"].str.startswith(cfg.cd_mun)]
    return df.groupby("h3_id")["ndvi_mean"].mean().reindex(grade["h3_id"]).rename("ndvi")


def area_vegetada(cfg, grade) -> pd.Series:
    classes = cfg.arborizacao["area_vegetada_classes"]
    v = gpd.read_file(cfg.gclim("area_vegetada"), columns=["reclass_25"]).to_crs(cfg.crs)
    v["peso"] = v["reclass_25"].map(classes).fillna(0.0)
    return fracao_coberta(grade, v[v["peso"] > 0], valor="peso").rename("area_vegetada")


def arvorometro(cfg, grade) -> pd.Series:
    """Plantios por km² na célula."""
    p = gpd.read_file(cfg.gclim("arvorometro"), columns=["QUANTIDADE"]).to_crs(cfg.crs)
    dentro = gpd.sjoin(p, grade[["h3_id", "geometry"]], how="inner", predicate="within")
    area = grade.set_index("h3_id").area / 1e6
    return (dentro.groupby("h3_id")["QUANTIDADE"].sum().reindex(area.index).fillna(0) / area).rename("arvorometro")


def inventario_arboreo(cfg, grade) -> pd.Series:
    """Árvores vivas do inventário por km² na célula, sem tocos e sem registros excluídos."""
    a = gpd.read_file(cfg.gclim("inventario_arboreo"), columns=["TIPO_INDIVIDUO", "STATUS_EXCLUSAO"])
    a = a[(a["TIPO_INDIVIDUO"] == "Árvore") & (a["STATUS_EXCLUSAO"] != "SIM")].to_crs(cfg.crs)
    dentro = gpd.sjoin(a, grade[["h3_id", "geometry"]], how="inner", predicate="within")
    area = grade.set_index("h3_id").area / 1e6
    return (dentro.groupby("h3_id").size().reindex(area.index).fillna(0) / area).rename("inventario_arboreo")


def brutos(cfg, grade) -> pd.DataFrame:
    """Os quatro componentes nas unidades de origem, por célula."""
    return pd.DataFrame({
        "ndvi": ndvi(cfg, grade).to_numpy(),
        "area_vegetada": area_vegetada(cfg, grade).reindex(grade["h3_id"]).to_numpy(),
        "inventario_arboreo": inventario_arboreo(cfg, grade).reindex(grade["h3_id"]).to_numpy(),
        "arvorometro": arvorometro(cfg, grade).reindex(grade["h3_id"]).to_numpy(),
    }, index=pd.Index(grade["h3_id"], name="h3_id"))


def componentes(cfg, grade) -> pd.DataFrame:
    return winsor_minmax(brutos(cfg, grade), cfg.arborizacao["winsorizacao"])


def calcular(cfg, grade) -> pd.Series:
    pesos = cfg.arborizacao["pesos_componentes"]
    return media_ponderada(componentes(cfg, grade), pesos).astype(float).rename("arborizacao")
