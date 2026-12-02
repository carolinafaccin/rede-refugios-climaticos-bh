"""Manifesto de etapas e linha de comando.

Consome: o JSON da cidade e os dados brutos.
Produz:  um parquet por etapa em `dados/saidas/<cenário>/` e, na etapa
         `saida`, o GeoPackage e o dicionário de dados.
Rodar:   python -m src.pipeline belo_horizonte
         python -m src.pipeline belo_horizonte --only demanda
         python -m src.pipeline belo_horizonte --from candidatos

O manifesto é só uma lista de pares com nome e função. Existe para reexecutar
uma etapa cara sem refazer tudo, porque alguns datasets são grandes e vêm de
disco lento.
"""

from __future__ import annotations

import argparse
import json

import pandas as pd

from . import candidatos, demanda, elegibilidade, exposicao, malha, saida, selecao
from .config import carregar
from .indicadores import (
    arborizacao,
    calor,
    densidade,
    equipamentos,
    resfriamento,
    vulnerabilidade,
)

INDICADORES = {
    "calor": calor,
    "vulnerabilidade": vulnerabilidade,
    "arborizacao": arborizacao,
    "distancia_resfriamento": resfriamento,
    "densidade": densidade,
    "equipamentos": equipamentos,
}


def etapa_grade(cfg):
    g = malha.grade(cfg)
    malha.ponte(cfg, g)
    print(f"  {len(g)} células, {g.area.sum() / 1e6:.1f} km², {g.qtd_dom.sum():.0f} domicílios")
    return g


def etapa_demanda(cfg):
    g = malha.grade(cfg)
    criterios = {}
    for nome, modulo in INDICADORES.items():
        s = modulo.calcular(cfg, g)
        criterios[nome] = s
        print(f"  {nome:24s} nulos={s.isna().sum():>4}  mediana={s.median():.3f}")

    fora = demanda.calcular(cfg, criterios)
    fora = pd.concat([pd.DataFrame(criterios).set_axis(g["h3_id"]), fora], axis=1)
    fora.to_parquet(cfg.etapa("demanda"))

    contagem = fora["nivel"].value_counts().sort_index()
    print(f"  IPR: min {fora['ipr'].min():.3f} mediana {fora['ipr'].median():.3f} max {fora['ipr'].max():.3f}")
    print(f"  células por nível: {contagem.to_dict()}")
    altos = fora["nivel"].isin(cfg.metas["niveis_elegiveis"]).sum()
    print(f"  níveis elegíveis {cfg.metas['niveis_elegiveis']}: {altos} células")
    return fora


def etapa_candidatos(cfg):
    g = malha.grade(cfg)
    d = pd.read_parquet(cfg.etapa("demanda"))
    c = candidatos.gerar(cfg, d, g)
    c.to_parquet(cfg.etapa("candidatos"))
    print(f"  {len(c)} candidatos em {c['h3_id'].nunique()} hexágonos")
    print(f"  por origem: {c['origem'].value_counts().to_dict()}")
    return c


def etapa_elegibilidade(cfg):
    import geopandas as gpd

    c = gpd.read_parquet(cfg.etapa("candidatos"))
    e = elegibilidade.aplicar(cfg, c)
    e.to_parquet(cfg.etapa("elegibilidade"))
    for col in [x for x in e.columns if x.startswith("passa_")]:
        print(f"  {col:24s} passam {e[col].sum():>6} de {len(e)}")
    print(f"  elegíveis: {e['elegivel'].sum()} em {e.loc[e['elegivel'], 'h3_id'].nunique()} hexágonos")
    return e


def _regionais(cfg):
    import geopandas as gpd

    r = gpd.read_file(cfg.pbh("regional"), columns=["NOME"]).to_crs(cfg.crs)
    return r.rename(columns={"NOME": "regional"})


def _regional_de(pontos, regionais):
    import geopandas as gpd

    reg = gpd.sjoin(pontos[["geometry"]], regionais[["regional", "geometry"]],
                    how="left", predicate="within")["regional"]
    return reg[~reg.index.duplicated()]


def etapa_selecao(cfg):
    import geopandas as gpd

    e = gpd.read_parquet(cfg.etapa("elegibilidade"))
    regionais = _regionais(cfg)
    g = malha.grade(cfg)

    from .candidatos import _areas_verdes
    from .indicadores import arborizacao

    verdes, ndvi = _areas_verdes(cfg, poligonos=True), arborizacao.ndvi(cfg, g)
    modo = cfg.metas["modo_selecao"]

    if modo in ("cobertura", "por_tipologia"):
        pop = malha.interpolar_extensiva(
            malha.ponte(cfg, g), malha.censo(cfg, ["v01006"])
        )["v01006"]
        if modo == "cobertura":
            sel = selecao.selecionar_por_cobertura(cfg, e, pop, g)
        else:
            tipo = selecao.atribuir_tipologia(cfg, e, verdes, ndvi)
            expo = exposicao.calcular(cfg, g)
            expo.to_parquet(cfg.etapa("exposicao"))
            dem = exposicao.demanda(cfg, pop, expo["exposicao"])
            reg = _regional_de(e, regionais)
            sel = selecao.selecionar_por_tipologia(cfg, e, pop, g, tipo, demanda=dem, regional=reg)
        sel = gpd.sjoin(
            sel, regionais[["regional", "geometry"]], how="left", predicate="within"
        ).drop(columns="index_right")
    else:
        sel = selecao.selecionar(cfg, e, regionais)

    if "tipologia" not in sel:
        sel["tipologia"] = selecao.atribuir_tipologia(cfg, sel, verdes, ndvi)
    sel = selecao.marcar_territorios_informais(cfg, sel)
    sel = selecao.marcar_vistoria(cfg, sel)

    # A fase 4 diz quantos verdes e institucionais ainda caberiam, mas não é
    # rede proposta. Fica num arquivo à parte, fora da lista e dos mapas.
    potencial = None
    if "fase" in sel:
        extra = sel["fase"].str.startswith("4_")
        potencial, sel = sel[extra], sel[~extra]
        potencial.to_parquet(cfg.etapa("potencial"))
    sel.to_parquet(cfg.etapa("selecao"))

    ent = selecao.subselecao_entregadores(cfg, sel)
    ent.to_parquet(cfg.etapa("entregadores"))
    print(f"  sub-seleção de entregadores: {len(ent)} áreas, "
          f"{ent['estabelecimentos_entrega'].min()} a "
          f"{ent['estabelecimentos_entrega'].max()} estabelecimentos num raio de "
          f"{cfg.entregadores['raio_busca_m']} m")

    if modo == "por_tipologia":
        print(f"  {len(sel)} áreas selecionadas")
    else:
        print(f"  {len(sel)} áreas selecionadas de {cfg.metas['n_areas']} pedidas")
    print(f"  por regional: {sel['regional'].value_counts().to_dict()}")
    print(f"  por tipologia: {sel['tipologia'].value_counts().to_dict()}")
    print(f"  em vila ou favela: {sel['requer_validacao_comunitaria'].sum()}")
    if "pop_coberta_acumulada" in sel:
        pop_total = malha.interpolar_extensiva(
            malha.ponte(cfg, g), malha.censo(cfg, ["v01006"])
        )["v01006"].sum()
        coberta = sel["pop_coberta_acumulada"].max()
        print(f"  população coberta pelo raio de cada tipologia, por percurso: "
              f"{coberta:.0f} de {pop_total:.0f} = {100 * coberta / pop_total:.1f}%")
    if potencial is not None:
        todas = pd.concat([sel, potencial]).sort_values("ordem")
        for fase, grupo in todas.groupby("fase"):
            pct = 100 * grupo["pop_coberta_acumulada"].iloc[-1] / pop_total
            print(f"  {fase:24s} {len(grupo):>4} áreas  "
                  f"{grupo['tipologia'].value_counts().to_dict()}  "
                  f"cobertura ao fim da fase {pct:.1f}%")
    return sel


def etapa_saida(cfg):
    import geopandas as gpd

    g = malha.grade(cfg)
    d = pd.read_parquet(cfg.etapa("demanda"))
    pop = malha.interpolar_extensiva(malha.ponte(cfg, g), malha.censo(cfg, ["v01006"]))["v01006"]
    indice = g.set_index("h3_id")[["geometry"]].join(d)

    # Moradores sem arredondar e exposição: é com eles que a seleção mede a
    # demanda e a cobertura, e o recálculo no QGIS precisa dos mesmos números.
    demanda_h3 = g.set_index("h3_id")[["geometry"]].join(pop.rename("moradores"))
    if cfg.etapa("exposicao").exists():
        expo = pd.read_parquet(cfg.etapa("exposicao"))
        demanda_h3 = demanda_h3.join(expo.drop(columns="exposicao").add_prefix("expo_")).join(expo["exposicao"])
        demanda_h3["demanda"] = exposicao.demanda(cfg, pop, expo["exposicao"]).reindex(demanda_h3.index)

    # Subcomponentes dos três critérios compostos, nas unidades de origem,
    # para a prefeitura ver o que pesa em cada hexágono (ADR-0041). Não
    # entram em nenhuma conta: o índice usa os critérios de `demanda`.
    vb, ab, db = vulnerabilidade.brutos(cfg, g), arborizacao.brutos(cfg, g), densidade.componentes(cfg, g)
    sub = pd.DataFrame({
        "vulnerabilidade_iqvu": vb["iqvu"],
        "vulnerabilidade_saneamento_pct": vb["saneamento_pct"],
        "arborizacao_ndvi": ab["ndvi"],
        "arborizacao_area_vegetada": ab["area_vegetada"],
        "arborizacao_arvores_km2": ab["inventario_arboreo"],
        "arborizacao_plantios_km2": ab["arvorometro"],
        "densidade_moradores_km2": db["residencial"],
        "densidade_comercio": db["comercio_de_rua"],
        "densidade_linhas_onibus": db["linhas_de_onibus"],
        "densidade_centralidades": db["centralidades"],
    })
    subcomponentes = g.set_index("h3_id")[["geometry"]].join(sub)

    # Em vez do ponto exato, a prefeitura recebe a região onde procurar o
    # local (área de busca) e a região que o refúgio atende (área de
    # influência), as duas medidas pela rede de caminhada (ADR-0024).
    sel = gpd.read_parquet(cfg.etapa("selecao"))
    rede = selecao.rede_caminhada(cfg)
    busca = selecao.areas_por_percurso(cfg, sel, cfg.metas["area_de_busca_m"], rede)
    influencia = selecao.areas_por_percurso(cfg, sel, selecao.raio_de(cfg, sel["tipologia"]), rede)

    # O que o recálculo da rede no QGIS precisa (ADR-0041): a tipologia e a
    # regional de cada elegível, os que disputam a seleção e as distâncias
    # de caminhada que a seleção mede.
    regionais = _regionais(cfg)
    cand = gpd.read_parquet(cfg.etapa("elegibilidade"))
    if cfg.metas["modo_selecao"] == "por_tipologia":
        from .candidatos import _areas_verdes

        verdes, ndvi = _areas_verdes(cfg, poligonos=True), arborizacao.ndvi(cfg, g)
        elegiveis = cand[cand["elegivel"]]
        tipo = selecao.atribuir_tipologia(cfg, elegiveis, verdes, ndvi)
        cand["tipologia"] = tipo
        cand["regional"] = _regional_de(cand, regionais)
        disputa = selecao.um_por_hexagono_e_tipologia(cfg, cand, tipo)
        cand["disputa_selecao"] = cand.index.isin(disputa.index)
        # A ordem em que a seleção percorre os candidatos, que decide os
        # empates exatos; o recálculo lê nessa ordem para dar o mesmo resultado.
        cand["ordem_disputa"] = pd.Series(range(1, len(disputa) + 1), index=disputa.index)
        cand["excluir"] = 0
        cobertura, vizinhos = selecao.tabelas_para_recalculo(
            cfg, disputa, g, rede, raio_max=1000, espacamento_max=800)
        print(f"  recálculo: {len(disputa)} candidatos na disputa, {len(cobertura)} pares candidato-hexágono "
              f"até 1 km e {len(vizinhos)} pares de candidatos até 800 m")
    else:
        cobertura = vizinhos = None

    saida.escrever(cfg, {
        "areas_prioritarias": sel,
        "area_de_busca": busca,
        "area_de_influencia": influencia,
        "areas_potenciais": gpd.read_parquet(cfg.etapa("potencial")) if cfg.etapa("potencial").exists() else None,
        "indice_h3": gpd.GeoDataFrame(indice.reset_index(), crs=g.crs),
        "subcomponentes_h3": gpd.GeoDataFrame(subcomponentes.reset_index(), crs=g.crs),
        "candidatos": cand,
        "demanda_h3": gpd.GeoDataFrame(demanda_h3.reset_index(), crs=g.crs),
        "cobertura": cobertura,
        "vizinhos": vizinhos,
    }, pop_total=pop.sum())


ETAPAS = [
    ("grade", etapa_grade),
    ("demanda", etapa_demanda),
    ("candidatos", etapa_candidatos),
    ("elegibilidade", etapa_elegibilidade),
    ("selecao", etapa_selecao),
    ("saida", etapa_saida),
]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cidade", help="nome do JSON em config/, sem a extensão (belo_horizonte)")
    p.add_argument("--only", help="roda só esta etapa")
    p.add_argument("--from", dest="desde", help="roda desta etapa em diante")
    p.add_argument("--cenario", help="grava neste cenário em vez do definido no JSON")
    p.add_argument("--ajuste", action="append", default=[],
                   help="troca um parâmetro do JSON, como vulnerabilidade.pesos_componentes.ivs_saude=0")
    args = p.parse_args()

    nomes = [n for n, _ in ETAPAS]
    if args.only:
        escolhidas = [args.only]
    elif args.desde:
        escolhidas = nomes[nomes.index(args.desde):]
    else:
        escolhidas = nomes

    if desconhecidas := set(escolhidas) - set(nomes):
        p.error(f"etapa desconhecida: {sorted(desconhecidas)}. Disponíveis: {nomes}")

    cfg = carregar(args.cidade)
    if args.cenario:
        cfg.metas["cenario"] = args.cenario
    for ajuste in args.ajuste:
        caminho, valor = ajuste.split("=", 1)
        *pais, chave = caminho.split(".")
        alvo = getattr(cfg, pais[0])
        for parte in pais[1:]:
            alvo = alvo[parte]
        alvo[chave] = json.loads(valor)
    for nome, funcao in ETAPAS:
        if nome in escolhidas:
            print(f"[{nome}]")
            funcao(cfg)


if __name__ == "__main__":
    main()
