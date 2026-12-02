"""Critério: distância ao resfriamento existente (peso 0,15).

Consome: as áreas verdes públicas do BH Verde enviadas pela GCLIM, os parques
         municipais, as unidades de conservação e da FPMZB das camadas de
         referência do IAP, e as coordenadas dos refúgios já implantados.
Produz:  Series `distancia_resfriamento` (metros) indexada por h3_id.
Sentido: direto — mais longe do resfriamento é mais prioritário.

Desde a v3 (ADR-0032) a infraestrutura de resfriamento é a base do BH Verde
que a GCLIM mandou (1.994 áreas: ELUP, parque, praça e unidade de
preservação), mais as unidades das camadas do Índice de Áreas Protegidas.
Antes era o recorte aberto do BH Verde, só praças e parques.

A metodologia manda recalcular este critério a cada ciclo, porque a própria
expansão da rede o altera. É o que impede o índice de apontar indefinidamente
para as mesmas áreas já atendidas por um refúgio recém-implantado.

Os dois refúgios já implantados, na Rua dos Carijós, 679 e na Avenida Olegário
Maciel, 742, entram pela lista `resfriamento.refugios_existentes`, com as
coordenadas do cadastro de endereços da PBH. Desde a v4 a lista tem também o
refúgio em implantação na Rua Goiás, marcado com `situacao` (ADR-0040). Se a
lista estiver vazia, o critério considera apenas parques e praças.
"""

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point


def infraestrutura(cfg) -> gpd.GeoDataFrame:
    """Parques, praças e refúgios que contam como resfriamento existente.

    Leva `tipo` e `nome` para que a camada possa ser conferida pela prefeitura
    no GeoPackage. O cálculo da distância usa só a geometria.
    """
    parques = gpd.read_file(
        cfg.pbh("parques"), columns=["NOME_UNIDADE_FPMZB"]
    ).to_crs(cfg.crs)
    parques = parques.rename(columns={"NOME_UNIDADE_FPMZB": "nome"}).assign(tipo="PARQUE MUNICIPAL")

    camadas = [parques[["tipo", "nome", "geometry"]], bh_verde(cfg)[["tipo", "nome", "geometry"]]]
    for camada in cfg.resfriamento.get("iap_camadas", []):
        iap = gpd.read_file(cfg.gclim("iap_referencia"), layer=camada).to_crs(cfg.crs)
        nome = next((c for c in ("NOME_UNIDA", "NOME_UCA") if c in iap.columns), None)
        iap = iap.assign(tipo="ÁREA PROTEGIDA (IAP)", nome=iap[nome] if nome else None)
        camadas.append(iap[["tipo", "nome", "geometry"]])
    if pontos := cfg.resfriamento["refugios_existentes"]:
        camadas.append(
            gpd.GeoDataFrame(
                {"tipo": "REFÚGIO EXISTENTE", "nome": [r["nome"] for r in pontos]},
                geometry=[Point(r["lon"], r["lat"]) for r in pontos], crs="EPSG:4326",
            ).to_crs(cfg.crs)
        )
    return gpd.GeoDataFrame(pd.concat(camadas, ignore_index=True), crs=cfg.crs)


def bh_verde(cfg) -> gpd.GeoDataFrame:
    """Áreas verdes públicas do BH Verde, com os itens da vistoria.

    `tipo` simplifica a destinação ("ELUP_LOTE, PRAÇA" vira praça). Os itens
    da vistoria só valem onde `Status da vistoria = Realizada`; nas outras
    áreas ficam vazios, porque a área não foi avaliada.
    """
    v = gpd.read_file(cfg.gclim("bh_verde")).to_crs(cfg.crs)
    dest = v["Destinação em CP"].fillna("").str.upper()
    padrao = "|".join(cfg.resfriamento["bh_verde_destinacoes"])
    v = v[dest.str.contains(padrao, regex=True) & (v.area >= cfg.resfriamento["area_minima_m2"])].copy()
    dest = v["Destinação em CP"].fillna("").str.upper()
    v["tipo"] = "ÁREA VERDE PÚBLICA (BH VERDE)"
    for chave, rotulo in [("ELUP", "ELUP (BH VERDE)"), ("UNIDADE DE PRESERVACAO", "UNIDADE DE PRESERVAÇÃO (BH VERDE)"),
                          ("PRAÇA", "PRAÇA (BH VERDE)"), ("PARQUE", "PARQUE (BH VERDE)")]:
        v.loc[dest.str.contains(chave), "tipo"] = rotulo
    v = v.rename(columns={"NOME_OFICIAL": "nome"})
    feita = v["Status da vistoria"].eq("Realizada")
    itens = {
        "vistoria_agua": "Água (lagos, cursos d'água, córregos, etc)",
        "vistoria_invasao": "Invasão",
        "vistoria_situacao_de_rua": "Presença de pessoas em situação de vulnerabilidade social",
        "vistoria_depredacao": "Depredação",
    }
    for novo, campo in itens.items():
        v[novo] = pd.to_numeric(v[campo], errors="coerce").where(feita)
    return v[["tipo", "nome", "Código BHVerde", "Status da vistoria", *itens, "geometry"]]


def calcular(cfg, grade) -> pd.Series:
    alvo = infraestrutura(cfg)[["geometry"]]
    centro = gpd.GeoDataFrame(
        grade[["h3_id"]], geometry=grade.geometry.centroid, crs=cfg.crs
    )
    # sjoin_nearest devolve a distância ao objeto mais próximo de qualquer tipo.
    perto = centro.sjoin_nearest(alvo, how="left", distance_col="dist")
    return (
        perto.groupby("h3_id")["dist"].min()
        .reindex(grade["h3_id"])
        .rename("distancia_resfriamento")
    )
