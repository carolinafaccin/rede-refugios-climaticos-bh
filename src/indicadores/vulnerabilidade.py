"""Critério: vulnerabilidade socioclimática (peso 0,25).

Consome: fontes.censo_dir — agregados por setor do Censo 2022; no método
         `ivs_iqvu_saneamento`, também o IVS-BH (fontes.pbh.ivs_saude), o
         IQVU-BH (fontes.iqvu) e as Unidades de Planejamento.
Produz:  Series `vulnerabilidade` (0 a 1) indexada por h3_id.
Sentido: direto — mais vulnerável é mais prioritário.

Desde a v3 o método padrão é o pedido pela GCLIM (ADR-0027): média de três
componentes de 0 a 1, o Índice de Vulnerabilidade da Saúde (IVS-BH), o Índice
de Qualidade de Vida Urbana (IQVU-BH) invertido e o saneamento do Censo 2022.
O método anterior, de quatro componentes do Censo, segue disponível com
`vulnerabilidade.metodo = "censo"` e é descrito a seguir.

O mapeamento de vulnerabilidade climática do ICLEI que a metodologia da GCLIM
cita como fonte ainda não foi recebido da SMMA. Enquanto isso o critério é a
média de quatro componentes materiais do Censo, na definição já validada pelo
índice de injustiça climática: renda, moradia precária, analfabetismo e
infraestrutura de saneamento.

Não entra estrutura etária de propósito. Manter idade fora do índice é o que
preserva a mortalidade por calor da faixa de 65 anos ou mais como evidência
independente na validação de plausibilidade.

Todos os componentes são percentuais ou médias, portanto variáveis intensivas,
e vão para a célula por média ponderada por domicílios.

Cada componente é winsorizado nos percentis 1 e 99 antes de ir para 0 a 1,
como no ADR-0012 do índice de injustiça climática. Sem isso, poucos setores
extremos comprimem todo o resto contra o zero: em Belo Horizonte a mediana do
critério cai de 0,071 para 0,025.
"""

import geopandas as gpd
import pandas as pd

from ..malha import censo, interpolar_intensiva, ponte

# Classes do IVS-BH em 0 a 1, de Baixo a Muito Elevado. "Não Avaliado" fica
# sem valor e a célula usa só a parte avaliada dos setores que a cortam.
IVS_CLASSES = {"Baixo": 0.0, "Médio": 1 / 3, "Elevado": 2 / 3, "Muito Elevado": 1.0}


def _por_setor(cfg) -> pd.DataFrame:
    comp = cfg.vulnerabilidade["componentes"]
    variaveis = {"v00001", "v01006"}
    for c in comp.values():
        variaveis |= set(c["numerador"]) | ({c["denominador"]} if isinstance(c.get("denominador"), str) else set())
    d = censo(cfg, sorted(variaveis))

    teto = cfg.vulnerabilidade["salario_minimo_ref"] * cfg.vulnerabilidade["teto_renda_salarios_minimos"]
    fora = pd.DataFrame(index=d.index)

    # Renda: invertida e com teto. Acima do teto a vulnerabilidade material é
    # tratada como zero; abaixo, cresce linearmente conforme a renda cai.
    renda = d[comp["renda"]["numerador"][0]]
    fora["renda"] = 1 - renda.clip(upper=teto) / teto

    for nome in ("moradia_precaria", "infraestrutura"):
        c = comp[nome]
        denom = d[c["denominador"]]
        # Soma simples contaria duas vezes o domicílio com mais de uma carência,
        # então o numerador é limitado ao total de domicílios do setor.
        num = d[c["numerador"]].sum(axis=1).clip(upper=denom)
        fora[nome] = (num / denom.replace(0, pd.NA)).fillna(0)

    c = comp["analfabetismo"]
    fora["analfabetismo"] = (
        d[c["numerador"]].sum(axis=1) / d[c["denominador"]].replace(0, pd.NA)
    ).fillna(0)

    return fora


def _winsor_minmax(df: pd.DataFrame, cfg) -> pd.DataFrame:
    lo, hi = cfg.vulnerabilidade["winsorizacao"]
    w = df.clip(lower=df.quantile(lo), upper=df.quantile(hi), axis=1)
    return (w - w.min()) / (w.max() - w.min())


def _media_por_area(grade, poligonos: gpd.GeoDataFrame, coluna: str) -> pd.Series:
    """Média de `coluna` na célula, ponderada pela área de cada polígono nela.

    Usa a área e não os domicílios porque as duas bases da PBH (setores de
    2010 e Unidades de Planejamento) não batem com a ponte do Censo 2022.
    """
    pedacos = gpd.overlay(grade[["h3_id", "geometry"]], poligonos[[coluna, "geometry"]].dropna(),
                          how="intersection", keep_geom_type=True)
    pedacos["a"] = pedacos.area
    pedacos["va"] = pedacos[coluna] * pedacos["a"]
    soma = pedacos.groupby("h3_id")[["va", "a"]].sum()
    return (soma["va"] / soma["a"]).reindex(grade["h3_id"])


def ivs_saude(cfg, grade) -> pd.Series:
    """IVS-BH de 0 (Baixo) a 1 (Muito Elevado), por célula."""
    ivs = gpd.read_file(cfg.pbh("ivs_saude"), columns=["IVS_2012"]).to_crs(cfg.crs)
    ivs["ivs"] = ivs["IVS_2012"].map(IVS_CLASSES)
    return _media_por_area(grade, ivs, "ivs")


def iqvu(cfg, grade) -> pd.Series:
    """IQVU-BH da série nova no ano mais recente, por célula (sem inverter)."""
    v = cfg.vulnerabilidade
    d = pd.read_csv(cfg.raw("iqvu"), sep=None, engine="python", encoding="latin-1")
    d.columns = [c.replace("ï»¿", "").strip() for c in d.columns]
    d = d[(d["ANO"] == v["iqvu_ano"]) & (d["SERIE"] == "NOVA SERIE")]
    valor = pd.to_numeric(d["IQVU"].astype(str).str.replace(",", "."), errors="coerce")
    por_up = pd.Series(valor.to_numpy(), index=d["CODUP"].astype(str))
    up = gpd.read_file(cfg.pbh("unidade_planejamento"), columns=["COD_UNID_PLANEJAMENTO"]).to_crs(cfg.crs)
    up["iqvu"] = up["COD_UNID_PLANEJAMENTO"].astype(str).map(por_up)
    return _media_por_area(grade, up, "iqvu")


def brutos(cfg, grade) -> pd.DataFrame:
    """IQVU-BH e saneamento nas unidades de origem, por célula, para conferir
    o critério no GeoPackage (camada de subcomponentes, ADR-0041)."""
    saneamento = interpolar_intensiva(ponte(cfg, grade), _por_setor(cfg)[["infraestrutura"]])["infraestrutura"]
    fora = pd.DataFrame(index=pd.Index(grade["h3_id"], name="h3_id"))
    fora["iqvu"] = iqvu(cfg, grade).to_numpy()
    fora["saneamento_pct"] = (100 * saneamento).reindex(fora.index)
    return fora


def componentes(cfg, grade) -> pd.DataFrame:
    """Os três componentes do método da GCLIM, já de 0 a 1, por célula."""
    saneamento = interpolar_intensiva(ponte(cfg, grade), _por_setor(cfg)[["infraestrutura"]])
    fora = pd.DataFrame(index=pd.Index(grade["h3_id"], name="h3_id"))
    fora["ivs_saude"] = ivs_saude(cfg, grade).to_numpy()
    q = iqvu(cfg, grade)
    fora["iqvu_invertido"] = (1 - (q - q.min()) / (q.max() - q.min())).to_numpy()
    fora["saneamento"] = _winsor_minmax(saneamento, cfg)["infraestrutura"].reindex(fora.index)
    return fora


def calcular(cfg, grade) -> pd.Series:
    if cfg.vulnerabilidade.get("metodo", "censo") == "ivs_iqvu_saneamento":
        # IVS-BH com peso 0,5 (ADR-0029): é de 2012, sobre o Censo 2010. Com
        # peso 0 ele sai, que é o teste sem IVS pedido na reunião de 27/10.
        from .componentes import media_ponderada

        pesos = cfg.vulnerabilidade["pesos_componentes"]
        return media_ponderada(componentes(cfg, grade), pesos).reindex(grade["h3_id"]).astype(float).rename("vulnerabilidade")
    por_celula = interpolar_intensiva(ponte(cfg, grade), _por_setor(cfg))
    # Cada componente vira 0 a 1 antes da média, para que nenhum domine por
    # estar numa escala maior que os outros.
    lo, hi = cfg.vulnerabilidade["winsorizacao"]
    w = por_celula.clip(
        lower=por_celula.quantile(lo), upper=por_celula.quantile(hi), axis=1
    )
    norm = (w - w.min()) / (w.max() - w.min())
    return norm.mean(axis=1).reindex(grade["h3_id"]).rename("vulnerabilidade")
