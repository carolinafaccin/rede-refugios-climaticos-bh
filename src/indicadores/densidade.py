"""Critério: densidade populacional e fluxo de pedestres (peso 0,10).

Consome: fontes.censo_dir para a população residente, e as camadas de
         atividade econômica e de itinerários de ônibus da PBH para o fluxo.
Produz:  Series `densidade` (0 a 1) indexada por h3_id.
Sentido: direto — mais gente é mais prioritário.
Rodar:   python -m src.pipeline <cidade> --only demanda

O critério do Quadro 4 é "densidade populacional / fluxo de pedestres", com
fonte "Censo 2022; contagens de fluxo em eixos comerciais, onde disponíveis".
As duas metades são calculadas e combinadas conforme `densidade.pesos`.

Medir só moradia subestima sistematicamente o centro. O Hipercentro tem 6.484
moradores por km², abaixo da mediana do município, e concentra o maior fluxo de
pedestres da cidade.

Não há contagem de fluxo publicada, então ele é estimado por dois proxies. O
comércio de rua mede fluxo de destino e as linhas de ônibus sobrepostas medem
fluxo de passagem. Os dois se correlacionam 0,598 entre si, ou seja, não são
redundantes. Desde a v3 (ADR-0031) entra também a fração da célula em
centralidade, a pedido da GCLIM: centralidade regional (manchas CR do
zoneamento da Lei 11.181/2019), centralidade local e perímetros do Programa
Perto de Casa, onde a prefeitura concentra o fluxo e a requalificação urbana.
Estabelecimentos MEI ficam de fora porque costumam estar
registrados no endereço de moradia: incluí-los eleva a correlação do proxy com
a densidade residencial de 0,599 para 0,803, que é o mesmo sinal já medido pela
outra metade do critério.
"""

import geopandas as gpd
import pandas as pd

from ..malha import censo, interpolar_extensiva, ponte


def _residencial(cfg, grade) -> pd.Series:
    """Pessoas por km². População é extensiva e se reparte por `peso_dom`."""
    pessoas = interpolar_extensiva(ponte(cfg, grade), censo(cfg, ["v01006"]))["v01006"]
    return pessoas / (grade.set_index("h3_id").area / 1e6)


def _comercio_de_rua(cfg, grade) -> pd.Series:
    """Estabelecimentos que geram circulação a pé, por célula."""
    a = gpd.read_file(
        cfg.pbh("atividade_economica"), columns=["CNAE_PRINCIPAL", "IND_MEI"]
    ).to_crs(cfg.crs)
    a["divisao"] = a["CNAE_PRINCIPAL"].astype(str).str.replace(r"\D", "", regex=True).str[:2]
    a = a[a["divisao"].isin(cfg.densidade["cnae_divisoes_fluxo"]) & (a["IND_MEI"] == "N")]
    dentro = gpd.sjoin(a, grade[["h3_id", "geometry"]], how="inner", predicate="within")
    return dentro.groupby("h3_id").size()


def _linhas_de_onibus(cfg, grade) -> pd.Series:
    """Linhas distintas que cruzam a célula, como medida de fluxo de passagem."""
    it = gpd.read_file(cfg.pbh("itinerario"), columns=["CODIGO_LINHA"]).to_crs(cfg.crs)
    cruza = gpd.sjoin(grade[["h3_id", "geometry"]], it, how="inner", predicate="intersects")
    return cruza.groupby("h3_id")["CODIGO_LINHA"].nunique()


def centralidades(cfg, grade) -> pd.Series:
    """Fração da célula dentro de alguma centralidade (regional, local ou Perto de Casa)."""
    from .componentes import fracao_coberta

    zon = gpd.read_file(cfg.pbh("zoneamento"), columns=["SIGLA_TIPO_ZONEAMENTO"]).to_crs(cfg.crs)
    partes = [
        zon[zon["SIGLA_TIPO_ZONEAMENTO"].isin(cfg.densidade["centralidades_zoneamento"])][["geometry"]],
        gpd.read_file(cfg.pbh("centralidade_local"), columns=[]).to_crs(cfg.crs)[["geometry"]],
        gpd.read_file(cfg.pbh("perto_de_casa"), columns=[]).to_crs(cfg.crs)[["geometry"]],
    ]
    uniao = gpd.GeoDataFrame(geometry=[pd.concat(partes).union_all()], crs=cfg.crs).explode(index_parts=False)
    return fracao_coberta(grade, uniao).rename("centralidades")


def componentes(cfg, grade) -> pd.DataFrame:
    """Os componentes brutos do critério, por célula."""
    partes = {
        "residencial": _residencial(cfg, grade),
        "comercio_de_rua": _comercio_de_rua(cfg, grade),
        "linhas_de_onibus": _linhas_de_onibus(cfg, grade),
        "centralidades": centralidades(cfg, grade),
    }
    return pd.DataFrame(
        {nome: s.reindex(grade["h3_id"]) for nome, s in partes.items()}
    ).fillna(0)


def calcular(cfg, grade) -> pd.Series:
    bruto = componentes(cfg, grade)
    # Cada metade vai a 0 e 1 antes de somar, para que contagem de
    # estabelecimento e pessoas por km² não se comparem em escalas diferentes.
    lo, hi = cfg.densidade["winsorizacao"]
    w = bruto.clip(lower=bruto.quantile(lo), upper=bruto.quantile(hi), axis=1)
    norm = (w - w.min()) / (w.max() - w.min())

    # Pesos pela regra do ADR-0029, relativos entre si: moradia e
    # centralidade valem 1; comércio e ônibus, as duas metades do fluxo,
    # 0,5 cada, como no ADR-0019.
    pesos = cfg.densidade["pesos"]
    combinado = sum(norm[nome] * peso for nome, peso in pesos.items()) / sum(pesos.values())
    return combinado.reindex(grade["h3_id"]).rename("densidade")
