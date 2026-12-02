"""Critério: intensidade da ilha de calor urbana (peso 0,30).

Consome: fontes.lst — temperatura de superfície média por célula H3 res9, um
         CSV ou um padrão de vários (os lotes do export do GEE). A coluna do
         valor e a do município vêm de fontes.lst_coluna e fontes.lst_coluna_mun.
Produz:  Series `calor` (°C) indexada por h3_id.
Sentido: direto — mais quente é mais prioritário.

Desde a v3 (ADR-0035) a LST é a média de setembro a abril de 2014 a 2024,
Landsat 8/9, a estação quente do projeto Calor e Saúde. Até a v2 era a média
de todas as imagens de 2014 a 2024, sem filtro sazonal; uma rodada
intermediária da v3 usou agosto a dezembro (ADR-0028).
"""

import pandas as pd


def calcular(cfg, grade) -> pd.Series:
    valor = cfg.fontes.get("lst_coluna", "temp_media_solo")
    mun = cfg.fontes.get("lst_coluna_mun", "CD_MUN")
    caminho = cfg.raw("lst")
    arquivos = sorted(caminho.parent.glob(caminho.name)) if "*" in caminho.name else [caminho]
    if not arquivos:
        raise FileNotFoundError(f"nenhum arquivo de LST em {caminho}")
    df = pd.concat(
        [pd.read_csv(a, usecols=["h3_id", mun, valor], dtype={mun: str}) for a in arquivos],
        ignore_index=True,
    )
    df = df[df[mun] == cfg.cd_mun]
    return df.groupby("h3_id")[valor].mean().reindex(grade["h3_id"]).rename("calor")
