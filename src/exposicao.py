"""Exposição: quem está na rua e circulando, além de quem mora (ADR-0033).

Consome: as abordagens de pessoas em situação de rua da SMASDH (jan a jul de
         2026), as centralidades e os proxies de fluxo do critério de
         densidade, e os galpões de reciclagem da SLU.
Produz:  DataFrame por h3_id com os componentes de 0 a 1 e a coluna
         `exposicao`, e a Series `demanda` usada na seleção.

A GCLIM pediu (parecer de 16/10/2026, item 5) que a cobertura não dependa só
de quanto a população residente se concentra, e incorpore pessoas em situação
de rua, centralidades, fluxo de pedestres e galpões de reciclagem. Isso entra
na seleção como demanda ponderada:

    demanda = moradores × (1 + beta × exposição)

Com beta = 1, um hexágono com exposição máxima conta o dobro dos seus
moradores. A meta de 80% continua medida em moradores. Galpões pesam 0,5 pela
regra do ADR-0029: são só oito, mal distribuídos, e a própria GCLIM pediu peso
menor para eles.
"""

import geopandas as gpd
import pandas as pd

from .indicadores import densidade
from .indicadores.componentes import media_ponderada, winsor_minmax


def situacao_de_rua(cfg, grade) -> pd.Series:
    """Abordagens por km² na célula. Cada abordagem é um registro de presença.

    Lê as abordagens já contadas por hexágono (`fontes.situacao_de_rua_h3`),
    e não os registros individuais da SMASDH, que não são públicos. Para
    atualizar com uma base nova de pontos, conte os pontos que caem dentro de
    cada hexágono da grade e grave `h3_id` e `abordagens` no mesmo arquivo.
    """
    contagem = pd.read_parquet(cfg.raw("situacao_de_rua_h3")).set_index("h3_id")["abordagens"]
    area = grade.set_index("h3_id").area / 1e6
    return (contagem.reindex(area.index).fillna(0) / area).rename("situacao_de_rua")


def galpoes(cfg, grade) -> pd.Series:
    """1 junto ao galpão, caindo linearmente até 0 no raio configurado."""
    gal = gpd.read_file(cfg.pbh("galpao_reciclagem"), columns=[]).to_crs(cfg.crs)
    centros = grade.set_index("h3_id").geometry.centroid
    d = centros.apply(lambda c: gal.distance(c).min())
    return (1 - d / cfg.exposicao["galpao_raio_m"]).clip(lower=0).rename("galpoes")


def calcular(cfg, grade) -> pd.DataFrame:
    dens = densidade.componentes(cfg, grade)
    bruto = pd.DataFrame({
        "situacao_de_rua": situacao_de_rua(cfg, grade).reindex(grade["h3_id"]).to_numpy(),
        "comercio_de_rua": dens["comercio_de_rua"].to_numpy(),
        "linhas_de_onibus": dens["linhas_de_onibus"].to_numpy(),
    }, index=pd.Index(grade["h3_id"], name="h3_id"))
    norm = winsor_minmax(bruto, cfg.exposicao["winsorizacao"])
    fora = pd.DataFrame(index=bruto.index)
    fora["situacao_de_rua"] = norm["situacao_de_rua"]
    fora["centralidades"] = dens["centralidades"].to_numpy()
    fora["fluxo"] = norm[["comercio_de_rua", "linhas_de_onibus"]].mean(axis=1)
    fora["galpoes"] = galpoes(cfg, grade).reindex(fora.index).to_numpy()
    fora["exposicao"] = media_ponderada(fora, cfg.exposicao["pesos_componentes"]).astype(float)
    return fora


def demanda(cfg, populacao: pd.Series, exposicao: pd.Series) -> pd.Series:
    beta = cfg.exposicao["beta"]
    return (populacao * (1 + beta * exposicao.reindex(populacao.index).fillna(0))).rename("demanda")
