"""Lê camadas vetoriais em GeoPackage ou GeoParquet.

Consome: o caminho de uma camada de `dados/entradas/`.
Produz:  um GeoDataFrame com as colunas pedidas e a geometria.
Rodar:   from src.leitura import ler_camada; ler_camada(cfg.pbh("declividade"), ["DECLIVIDADE_PERCENTUAL"])

Quase todas as entradas são GeoPackage. As que passariam de 100 MB, o limite
do GitHub por arquivo, estão em GeoParquet, que comprime a geometria.
O formato sai da extensão do arquivo, então trocar uma base de formato é só
trocar o caminho no JSON da cidade.
"""

from __future__ import annotations

from pathlib import Path

import geopandas as gpd


def ler_camada(caminho: Path, colunas: list[str] | None = None) -> gpd.GeoDataFrame:
    if Path(caminho).suffix == ".parquet":
        return gpd.read_parquet(caminho, columns=None if colunas is None else [*colunas, "geometry"])
    return gpd.read_file(caminho, columns=colunas)
