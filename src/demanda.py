"""Normaliza os critérios e calcula o Índice de Prioridade Territorial.

Consome: uma Series por critério da Etapa A, indexada por h3_id.
Produz:  DataFrame com cada critério normalizado, o IPR e o nível de 1 a 7.
Rodar:   python -m src.pipeline <cidade> --only demanda

Cada variável vai para 0 a 1 por reescalonamento min-max sobre as células do
município. Critério de sentido invertido, em que o valor bruto mais alto
indica menor urgência, entra como 1 menos o normalizado, de modo que valor
alto signifique sempre mais prioridade. O IPR é a soma ponderada e varia
entre 0 e 1 por construção.

Critério listado em `metas.saturacao_m` é cortado no teto antes da
normalização (ADR-0023). Sem isso, uma cauda longa de poucas células joga o
resto da cidade perto de zero e o critério perde o peso que deveria ter.
"""

from __future__ import annotations

import mapclassify
import pandas as pd


def normalizar(s: pd.Series, sentido: str, teto: float | None = None) -> pd.Series:
    """Min-max de 0 a 1, invertendo quando o critério é de sentido invertido.

    Com `teto`, todo valor acima dele conta como o próprio teto.
    """
    if sentido not in ("direto", "invertido"):
        raise ValueError(f"sentido desconhecido: {sentido}")
    if teto is not None:
        s = s.clip(upper=teto)
    menor, maior = s.min(), s.max()
    if pd.isna(menor) or maior == menor:
        # Critério sem variação não distingue célula nenhuma e não pontua.
        return pd.Series(0.0, index=s.index, name=s.name)
    n = (s - menor) / (maior - menor)
    return (1 - n if sentido == "invertido" else n).rename(s.name)


def calcular(cfg, criterios: dict[str, pd.Series]) -> pd.DataFrame:
    """Soma ponderada dos critérios normalizados."""
    if set(criterios) != set(cfg.pesos):
        raise ValueError(
            f"critérios {sorted(criterios)} não batem com os pesos {sorted(cfg.pesos)}"
        )

    # Célula sem dado num critério recebe zero naquele critério, o que é
    # conservador: a ausência de evidência não vira prioridade.
    tetos = cfg.metas.get("saturacao_m", {})
    norm = pd.DataFrame({
        nome: normalizar(s, cfg.sentido[nome], tetos.get(nome)).fillna(0.0)
        for nome, s in criterios.items()
    })
    ipr = sum(norm[nome] * peso for nome, peso in cfg.pesos.items())

    fora = norm.add_prefix("norm_")
    fora["ipr"] = ipr
    fora["nivel"] = niveis(
        ipr, cfg.metas["niveis_prioridade"], cfg.metas["metodo_quebra"]
    )
    return fora


QUEBRAS = {
    "amplitude_igual": mapclassify.EqualInterval,
    "quantil": mapclassify.Quantiles,
    "jenks": mapclassify.NaturalBreaks,
}


def niveis(ipr: pd.Series, k: int, metodo: str = "amplitude_igual") -> pd.Series:
    """Classifica o IPR em k níveis ordinais.

    A metodologia define faixas de amplitude igual como padrão e só prefere
    quebras naturais quando a distribuição é muito assimétrica. A do IPR de
    Belo Horizonte não é, e Jenks jogava 54% da cidade nos níveis V a VII,
    o que esvaziava o corte da Etapa 1.
    """
    if metodo not in QUEBRAS:
        raise ValueError(f"método de quebra desconhecido: {metodo}")
    validos = ipr.dropna()
    classes = QUEBRAS[metodo](validos.values, k=k).yb + 1
    return pd.Series(classes, index=validos.index).reindex(ipr.index).astype("Int64")
